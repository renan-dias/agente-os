# AGENTE/OS: se você permitir no painel Aprendizado, os comandos do terminal ficam num registro local.
if [ -n "$BASH_VERSION" ] && [ -f "$HOME/.agenteos/aprender-comandos" ]; then
  __agenteos_cmd() { local c; c=$(HISTTIMEFORMAT= history 1); [ -n "$c" ] && printf '%s\n' "$c" >> "$HOME/.agenteos/comandos.log"; }
  case ";$PROMPT_COMMAND;" in *__agenteos_cmd*) ;; *) PROMPT_COMMAND="__agenteos_cmd${PROMPT_COMMAND:+;$PROMPT_COMMAND}";; esac
fi
