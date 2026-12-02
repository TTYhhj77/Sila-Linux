# Sila Linux — Default Fish Configuration
# Deployed to /etc/skel/.config/fish/config.fish

# Suppress default verbose fish greeting
set -g fish_greeting ""

# Syntax highlighting colors aligned with Sila Slate & Mineral Teal
set -g fish_color_normal E5E9F0
set -g fish_color_command 3EA3A3
set -g fish_color_param D8DEE9
set -g fish_color_quote A3BE8C
set -g fish_color_redirection 88C0D0
set -g fish_color_end 81A1C1
set -g fish_color_error BF616A
set -g fish_color_comment 6B7785
set -g fish_color_autosuggestion 5C6773
set -g fish_color_operator 3EA3A3
set -g fish_color_escape EBCB8B
set -g fish_color_cwd 3EA3A3
set -g fish_color_valid_path --underline

# Practical, non-intrusive abbreviations (expand cleanly so users learn real commands)
if status is-interactive
    abbr -a ll 'ls -lah --color=auto'
    abbr -a la 'ls -A --color=auto'
    abbr -a upd 'sudo apt update && sudo apt upgrade'
    abbr -a sysinfo 'fastfetch --config /usr/share/sila/fastfetch/config.jsonc'

    # Show Sila Linux system summary on interactive terminal open.
    # Users can silence this by creating ~/.config/sila/quiet-terminal
    if not test -f "$HOME/.config/sila/quiet-terminal"
        if command -q fastfetch
            if test -f /usr/share/sila/fastfetch/config.jsonc
                fastfetch --config /usr/share/sila/fastfetch/config.jsonc
            else
                fastfetch
            end
        end
    end
end
