package main

import (
	"os"
	"path/filepath"
	"testing"
)

func writeMacroFile(t *testing.T, content string) string {
	t.Helper()
	p := filepath.Join(t.TempDir(), "macro.txt")
	if err := os.WriteFile(p, []byte(content), 0o644); err != nil {
		t.Fatal(err)
	}
	return p
}

func TestMacroEmptyValueCountsAsKey(t *testing.T) {
	p := writeMacroFile(t, "vn:Viet Nam\ndel:\n")
	m := NewMacroTable(false)
	if err := m.LoadFromFile(p); err != nil {
		t.Fatal(err)
	}
	if !m.HasKey("del") {
		t.Errorf("empty-value macro 'del' should count as existing key")
	}
	if !m.HasPrefix("del") {
		t.Errorf("empty-value macro 'del' should count as existing prefix")
	}
}

func TestMacroHasPrefixHonorsAutoCapitalize(t *testing.T) {
	p := writeMacroFile(t, "vn:Viet Nam\n")
	m := NewMacroTable(true)
	if err := m.LoadFromFile(p); err != nil {
		t.Fatal(err)
	}
	if !m.HasPrefix("VN") {
		t.Errorf("HasPrefix(VN) with auto-capitalize should match stored lowercased key vn")
	}
	if !m.HasPrefix("V") {
		t.Errorf("HasPrefix(V) with auto-capitalize should match")
	}
}

func TestMacroLongLineLoadsWhole(t *testing.T) {
	long := "k:"
	for len(long) < 100000 {
		long += "x"
	}
	p := writeMacroFile(t, "a:1\n"+long+"\n")
	m := NewMacroTable(false)
	if err := m.LoadFromFile(p); err != nil {
		t.Fatal(err)
	}
	if !m.HasKey("k") {
		t.Errorf("long-value macro should load whole (ReadLine isPrefix truncation)")
	}
}
