# Sila Linux — Fast, Zero-Dependency Fish Prompt
# Uses standard Unicode only (no Nerd Font glyphs required).

function fish_prompt
    set -l last_status $status

    # User & host (muted slate)
    set_color 8B96A3
    printf '%s@%s ' $USER (prompt_hostname)

    # Current working directory (Mineral Teal)
    set_color --bold 3EA3A3
    printf '%s' (prompt_pwd)

    # Git branch if inside a repository (uses built-in fish_git_prompt)
    set -g __fish_git_prompt_showdirtystate 1
    set -g __fish_git_prompt_showuntrackedfiles 0
    set -g __fish_git_prompt_char_dirtystate '*'
    set -g __fish_git_prompt_char_stagedstate '+'
    set -g __fish_git_prompt_color 9AA5B4
    set -l git_info (fish_git_prompt ' (%s)')
    if test -n "$git_info"
        set_color 9AA5B4
        printf '%s' "$git_info"
    end

    # Non-zero exit code indicator
    if test $last_status -ne 0
        set_color BF616A
        printf ' [%d]' $last_status
    end

    # Clean prompt chevron
    set_color --bold 3EA3A3
    printf ' › '
    set_color normal
end
