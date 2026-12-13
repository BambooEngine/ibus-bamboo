package config

import (
	"encoding/json"
	"fmt"
	"io/ioutil"
	"log"
	"os"

	"github.com/BambooEngine/bamboo-core"
)

const (
	configDir        = "%s/.config/ibus-%s"
	configFile       = "%s/ibus-%s.config.json"
	mactabFile       = "%s/ibus-%s.macro.text"
	sampleMactabFile = "data/macro.tpl.txt"
)

type Config struct {
	InputMethod            string
	InputMethodDefinitions map[string]bamboo.InputMethodDefinition
	OutputCharset          string
	Flags                  uint
	IBflags                uint
	Shortcuts              [10]uint32
	DefaultInputMode       int
	InputModeMapping       map[string]int
}

func GetConfigDir(ngName string) string {
	if xdg := os.Getenv("XDG_CONFIG_HOME"); xdg != "" {
		return fmt.Sprintf("%s/ibus-bamboo", xdg)
	}
	if home, err := os.UserHomeDir(); err == nil && home != "" {
		return fmt.Sprintf(configDir, home, "bamboo")
	}
	return fmt.Sprintf(configDir, "~", "bamboo")
}

func GetMacroPath(engineName string) string {
	return fmt.Sprintf(mactabFile, GetConfigDir(engineName), engineName)
}

func GetConfigPath(engineName string) string {
	return fmt.Sprintf(configFile, GetConfigDir(engineName), engineName)
}

func DefaultCfg() Config {
	return Config{
		InputMethod:            "Telex",
		OutputCharset:          "Unicode",
		InputMethodDefinitions: bamboo.GetInputMethodDefinitions(),
		Flags:                  bamboo.EstdFlags,
		IBflags:                IBstdFlags,
		Shortcuts:              [10]uint32{1, 126, 0, 0, 0, 0, 0, 0, 5, 117},
		DefaultInputMode:       PreeditIM,
		InputModeMapping:       map[string]int{},
	}
}

func LoadConfig(engineName string) *Config {
	var c = DefaultCfg()
	if engineName == "bamboous" {
		c.DefaultInputMode = UsIM
		c.IBflags = IBUsStdFlags
		return &c
	}

	data, err := ioutil.ReadFile(GetConfigPath(engineName))
	if err == nil {
		if err := json.Unmarshal(data, &c); err != nil {
			log.Printf("LoadConfig: %s", err)
		}
	}
	// A config file with explicit nulls would leave nil maps behind;
	// the engine writes to InputModeMapping on every focus event.
	if c.InputModeMapping == nil {
		c.InputModeMapping = map[string]int{}
	}
	if c.InputMethodDefinitions == nil {
		c.InputMethodDefinitions = bamboo.GetInputMethodDefinitions()
	}

	return &c
}

func SaveConfig(c *Config, engineName string) {
	data, err := json.MarshalIndent(c, "", "  ")
	if err != nil {
		return
	}

	if err := os.MkdirAll(GetConfigDir(engineName), 0755); err != nil {
		log.Println(err)
		return
	}
	err = ioutil.WriteFile(fmt.Sprintf(configFile, GetConfigDir(engineName), engineName), data, 0644)
	if err != nil {
		log.Println(err)
	}

}
