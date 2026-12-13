package config

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestLoadConfigNilMapsAfterNullJSON(t *testing.T) {
	dir := t.TempDir()
	t.Setenv("XDG_CONFIG_HOME", dir)
	c := LoadConfig("bamboo")
	if c.InputModeMapping == nil {
		t.Fatalf("InputModeMapping nil after load (engine writes to it per focus event)")
	}
	if c.InputMethodDefinitions == nil {
		t.Fatalf("InputMethodDefinitions nil after load")
	}
	// Simulate a config file carrying explicit nulls.
	cfgPath := GetConfigPath("bamboo")
	if err := os.MkdirAll(filepath.Dir(cfgPath), 0o755); err != nil {
		t.Fatal(err)
	}
	nullCfg := `{"InputModeMapping":null,"InputMethodDefinitions":null,"InputMethod":"Telex","OutputCharset":"Unicode"}`
	if err := os.WriteFile(cfgPath, []byte(nullCfg), 0o644); err != nil {
		t.Fatal(err)
	}
	c2 := LoadConfig("bamboo")
	if c2.InputModeMapping == nil {
		t.Fatalf("InputModeMapping nil after null JSON (assignment would panic)")
	}
	if c2.InputMethodDefinitions == nil {
		t.Fatalf("InputMethodDefinitions nil after null JSON")
	}
	c2.InputModeMapping["x"] = 1
}

func TestGetConfigDirHonorsXDG(t *testing.T) {
	dir := t.TempDir()
	t.Setenv("XDG_CONFIG_HOME", dir)
	got := GetConfigDir("bamboo")
	want := filepath.Join(dir, "ibus-bamboo")
	if got != want {
		t.Errorf("GetConfigDir = %q, want %q", got, want)
	}
	if strings.Contains(got, "~") {
		t.Errorf("GetConfigDir contains literal tilde: %q", got)
	}
}

func TestSaveConfigCreatesDirAndRoundsTrip(t *testing.T) {
	dir := t.TempDir()
	t.Setenv("XDG_CONFIG_HOME", dir)
	c := DefaultCfg()
	c.InputModeMapping["testapp"] = 2
	SaveConfig(&c, "bamboo")
	c2 := LoadConfig("bamboo")
	if c2.InputModeMapping["testapp"] != 2 {
		t.Errorf("round-trip mapping = %v, want 2 (dir %s)", c2.InputModeMapping, GetConfigDir("bamboo"))
	}
}
