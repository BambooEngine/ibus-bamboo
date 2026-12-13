package main

import (
	"ibus-bamboo/config"
	"testing"
)

// Hexadecimal input: typing u<hex> then Enter must commit decoded rune, not decimal number.
func TestHexadecimalCommitsDecodedRune(t *testing.T) {
	e, fe := newRegressionEngine(config.PreeditIM)
	e.setupHexadecimalProcessKeyEvent()
	for _, k := range []uint32{'1', 'e', 'a', '1'} {
		if !e.hexadecimalProcessKeyEvent(k, 0, 0) {
			t.Fatalf("hex digit %q not consumed", rune(k))
		}
	}
	if !e.hexadecimalProcessKeyEvent(IBusReturn, 0, 0) {
		t.Fatalf("Return not consumed")
	}
	want := "\u1ea1"
	if got := fe.getCommitText(); got != want {
		t.Errorf("hex commit = %q (%U), want %q (U+1EA1)", got, []rune(got), want)
	}
}

// Space after hex digits must also commit decoded rune.
func TestHexadecimalSpaceCommitsDecodedRune(t *testing.T) {
	e, fe := newRegressionEngine(config.PreeditIM)
	e.setupHexadecimalProcessKeyEvent()
	for _, k := range []uint32{'4', '1'} {
		e.hexadecimalProcessKeyEvent(k, 0, 0)
	}
	e.hexadecimalProcessKeyEvent(IBusSpace, 0, 0)
	if got := fe.getCommitText(); got != "A" {
		t.Errorf("hex space commit = %q, want %q", got, "A")
	}
}
