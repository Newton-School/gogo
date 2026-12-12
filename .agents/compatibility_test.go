package contributor

import (
	"go/types"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"testing"

	"golang.org/x/exp/apidiff"
	"golang.org/x/mod/semver"
	"golang.org/x/tools/go/packages"
)

const framework = "github.com/Newton-School/gogo"

var modules = []string{"", "admin", "async", "async/redis", "connectors/postgres", "connectors/redis"}

func command(t *testing.T, dir, name string, args ...string) string {
	t.Helper()
	cmd := exec.CommandContext(t.Context(), name, args...)
	cmd.Dir = dir
	// A contributor's opt-in database or HTTP fixture must never receive old client traffic.
	for _, env := range os.Environ() {
		if !strings.HasPrefix(env, "GOGO_") && !strings.HasPrefix(env, "SHOWCASE_") {
			cmd.Env = append(cmd.Env, env)
		}
	}
	output, err := cmd.Output()
	if err != nil {
		if exit, ok := err.(*exec.ExitError); ok {
			output = append(output, exit.Stderr...)
		}
		t.Fatalf("%s %s: %v\n%s", name, strings.Join(args, " "), err, output)
	}
	return string(output)
}

func TestCompatibility(t *testing.T) {
	root, err := filepath.Abs("..")
	if err != nil {
		t.Fatal(err)
	}
	tag := os.Getenv("BASELINE_TAG")
	if tag == "" {
		tag = strings.TrimSpace(command(t, root, "git", "describe", "--tags", "--abbrev=0", "--match", "v[0-9]*", "HEAD"))
	}
	if !semver.IsValid(tag) {
		t.Fatalf("expected a root release tag, got %q", tag)
	}
	t.Logf("Comparing with %s", tag)
	previous := t.TempDir()
	archive := filepath.Join(t.TempDir(), "source.tar")
	command(t, root, "git", "archive", "--format=tar", "--output="+archive, "refs/tags/"+tag)
	command(t, previous, "tar", "-xf", archive)

	t.Run("public_API", func(t *testing.T) {
		old := publicPackages(t, previous)
		current := publicPackages(t, root)
		for path, before := range old {
			after, ok := current[path]
			if !ok {
				t.Errorf("removed public package %s", path)
				continue
			}
			for _, change := range apidiff.Changes(before, after).Changes {
				// The release number changes intentionally. Its name and type must still match.
				if (path == framework || path == framework+"/core/management") &&
					strings.HasPrefix(change.Message, "Version: value changed from ") {
					continue
				}
				if !change.Compatible {
					t.Errorf("%s: %s", path, change.Message)
				}
			}
		}
		t.Logf("Checked %d released packages", len(old))
	})

	t.Run("existing_application", func(t *testing.T) {
		// Keep all released client code, including its generated files. Only
		// the dependency selection in this temporary module may change.
		t.Setenv("GOWORK", "off")
		app := filepath.Join(previous, "examples", "showcase")
		useLocalModules(t, app, root, modules...)
		command(t, app, "go", "test", "-mod=mod", "-count=1", "./...")
	})

	t.Run("generated_application", func(t *testing.T) {
		// Generate with the old CLI and the old management commands. Upgrade
		// just the module references and check the original descriptors.
		binary := buildCLI(t, previous)
		app := generateApplication(t, binary, previous)
		useLocalModules(t, app, root, "", "connectors/postgres")
		command(t, app, "go", "test", "-mod=mod", "-count=1", "./...")
		command(t, app, "go", "run", "manage.go", "generate", "--check")
		command(t, app, "go", "run", "./services/sessions", "check")
	})
}

func useLocalModules(t *testing.T, app, root string, dirs ...string) {
	t.Helper()
	args := []string{"mod", "edit"}
	for _, dir := range dirs {
		path := strings.TrimSuffix(framework+"/"+dir, "/")
		args = append(args, "-replace="+path+"="+filepath.Join(root, dir))
	}
	command(t, app, "go", args...)
}

func publicPackages(t *testing.T, root string) map[string]*types.Package {
	t.Helper()
	cfg := &packages.Config{
		Context: t.Context(),
		Dir:     root,
		Env:     append(os.Environ(), "GOWORK="+filepath.Join(root, "go.work")),
		Mode:    packages.LoadTypes,
	}
	loaded, err := packages.Load(cfg, ".", "./core/...", "./admin/...", "./async/...",
		"./async/redis/...", "./connectors/postgres/...", "./connectors/redis/...")
	if err != nil {
		t.Fatal(err)
	}
	if packages.PrintErrors(loaded) != 0 {
		t.Fatal("cannot compare incomplete API information")
	}
	result := make(map[string]*types.Package)
	for _, pkg := range loaded {
		if pkg.Name != "main" && !strings.Contains(pkg.PkgPath+"/", "/internal/") {
			result[pkg.PkgPath] = pkg.Types
		}
	}
	for _, dir := range modules {
		path := strings.TrimSuffix(framework+"/"+dir, "/")
		if result[path] == nil {
			t.Fatalf("missing public module %s", path)
		}
	}
	return result
}
