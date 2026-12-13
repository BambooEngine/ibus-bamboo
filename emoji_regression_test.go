package main

import (
	"os"
	"path/filepath"
	"testing"
)

func TestLoadEmojiOneSkipsBadCodepoints(t *testing.T) {
	p := filepath.Join(t.TempDir(), "emoji.json")
	data := `{"1F600":{"keywords":["happy"],"ascii":[]},"XYZ":{"keywords":["bogus"]}}`
	if err := os.WriteFile(p, []byte(data), 0o644); err != nil {
		t.Fatal(err)
	}
	trie, err := loadEmojiOne(p)
	if err != nil {
		t.Fatalf("valid entries present, unexpected err: %v", err)
	}
	if trie == nil {
		t.Fatalf("trie nil")
	}
	if FindPrefix(trie, "happy") == nil {
		t.Errorf("valid entry lost because sibling entry bad")
	}
	if FindPrefix(trie, "bogus") != nil {
		t.Errorf("bad-codepoint entry should be skipped, found bogus")
	}
}

func TestLoadEmojiOneBadJSONReturnsError(t *testing.T) {
	p := filepath.Join(t.TempDir(), "emoji.json")
	if err := os.WriteFile(p, []byte("not json{"), 0o644); err != nil {
		t.Fatal(err)
	}
	if _, err := loadEmojiOne(p); err == nil {
		t.Errorf("fully invalid JSON should return error, got nil")
	}
}
