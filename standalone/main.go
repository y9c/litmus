// Single-file launcher for the x86-64 Linux runtime.
package main

import (
	"bytes"
	"crypto/sha256"
	_ "embed"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"syscall"
)

//go:embed runtime.tar.gz
var archive []byte
var version, digest string

func unpack() (string, error) {
	cache, err := os.UserCacheDir()
	if err != nil {
		return "", err
	}
	base := filepath.Join(cache, "litmus")
	if err = os.MkdirAll(base, 0700); err != nil {
		return "", err
	}
	st, err := os.Lstat(base)
	if err != nil {
		return "", err
	}
	if !st.IsDir() || st.Mode().Perm()&0022 != 0 || st.Sys().(*syscall.Stat_t).Uid != uint32(os.Getuid()) {
		return "", fmt.Errorf("unsafe cache directory %s", base)
	}
	dir := filepath.Join(base, digest)
	ready := func() bool {
		b, e := os.ReadFile(filepath.Join(dir, ".complete"))
		return e == nil && string(b) == digest
	}
	if ready() {
		return dir, nil
	}
	if fmt.Sprintf("%x", sha256.Sum256(archive)) != digest {
		return "", fmt.Errorf("invalid runtime checksum")
	}
	tmp, err := os.MkdirTemp(base, ".install-")
	if err != nil {
		return "", err
	}
	defer os.RemoveAll(tmp)
	fmt.Fprintln(os.Stderr, "LITMUS is extracting its runtime to", base)
	cmd := exec.Command("/usr/bin/tar", "-xzf", "-", "--no-same-owner", "-C", tmp)
	cmd.Stdin = bytes.NewReader(archive)
	cmd.Stderr = os.Stderr
	cmd.Env = []string{"PATH=/usr/bin:/bin"}
	if err = cmd.Run(); err != nil {
		return "", err
	}
	if err = os.WriteFile(filepath.Join(tmp, ".complete"), []byte(digest), 0600); err != nil {
		return "", err
	}
	if err = os.Rename(tmp, dir); err != nil && !ready() {
		return "", err
	}
	return dir, nil
}
func run() error {
	if len(os.Args) == 2 && os.Args[1] == "--version" {
		fmt.Println("LITMUS", version)
		return nil
	}
	dir, err := unpack()
	if err != nil {
		return err
	}
	os.Setenv("PATH", dir+"/bin:"+os.Getenv("PATH"))
	os.Setenv("LD_LIBRARY_PATH", dir+"/lib")
	os.Setenv("PYTHONNOUSERSITE", "1")
	os.Setenv("PYTHONDONTWRITEBYTECODE", "1")
	os.Unsetenv("PYTHONHOME")
	os.Unsetenv("PYTHONPATH")
	os.Unsetenv("VIRTUAL_ENV")
	py := dir + "/bin/python3"
	return syscall.Exec(py, append([]string{py, dir + "/pipeline/run.py"}, os.Args[1:]...), os.Environ())
}
func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, "litmus:", err)
		os.Exit(1)
	}
}
