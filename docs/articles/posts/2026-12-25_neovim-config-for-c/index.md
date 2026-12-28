---
date: 2026-12-25T12:00:00
authors:
  - richard
categories:
  - C programming
tags:
  - C
links:
  - dotfiles on GitHub: https://github.com/vanderoost/dotfiles
---

# Configuring Ghostty and Neovim for C programming in 2027

![Ghostty and Neovim config for C in 2027](youtube:s4sXpGGwEb4)

I've been getting a lot of questions lately about the Terminal setup in my C programming
screencasts.

So in this article I'll walk you through my full Ghostty / Neovim config. I'll show
the way I set it up, focusing on making it useful for coding in C specifically.

<!-- more -->

I'm using Neovim on macOS, inside [Ghostty](https://ghostty.org/) and
[tmux](https://github.com/tmux/tmux/wiki). So I'll briefly go over the configs I use for
those.

We'll start with some common setup that is not C specific. And then I'll slowly add
improvements that make life easier when editing C files.

At the time of writing this, I'm on Neovim version `0.12.6`.

## A note on macOS

I'm using macOS. If you're not on macOS, that's completely fine, most of this stuff will
be OS agnostic. You can still follow along with most of this article.

But the OS you're on affects the way we install our tools. We have to install Ghostty,
tmux and Neovim. For macOS, [Homebrew](https://brew.sh/) works great:

```bash
brew install ghostty
brew install tmux
brew install neovim
```

On most Linux distros I'm aware of, these can all be installed with the standard
package managers.

All three of these tools can be configured with regular dotfiles that live in the
standard `XDG_CONFIG_HOME` directory. On most systems that I've seen, this is located at
`~/.config/`.

Another thing worth mentioning is that I map my ++caps-lock++ key to be ++ctrl++. And
I've mapped my left ++ctrl++ key to be ++esc++.

The way I've done this is by installing a `.plist` XML file. More on this in my [macOS
setup article](../2026-11-13_macos-bootstrap/index.md/#remapping-keys).

## Ghostty

Out of the box, this is what Ghostty looks like on macOS:

![Default Ghostty](default-ghostty.png)

Ghostty has great support for customization through standard dotfiles. They also have
very detailed [documentation](https://ghostty.org/docs/config/reference) that explains
the plethora of settings you can have in your config file.

This is my Ghostty config:

```ini title="~/.config/ghostty/config"
background = 12131c
background-blur = 48
background-opacity = 0.85
custom-shader = shaders/cursor_warp.glsl
font-thicken = true
keybind = shift+enter=text:\x1b\r
macos-titlebar-style = hidden
mouse-hide-while-typing = true
mouse-scroll-multiplier = 1
theme = light:TokyoNight Day,dark:TokyoNight Night
window-colorspace = display-p3
window-padding-balance = true
```

I'm using the Tokyonight theme which I also use in Neovim, so they work well together.

Because of my semi-transparent background, I'm using a slightly darker background color.
I've used this [color tool](https://oklch.com/#0.19,0.0211,279.34,100) to carefully pick
a darker shade of the Tokyonight background.

Only making the background transparent is not enough, because now we can see right
through it and we see all the little details of my desktop background. Making it blurry
fixes this, and allows us to focus on the terminal text while still having this subtle
see-through effect of whatever is behind our terminal window.

Another big improvement, in my opinion, is removing the macOS title bar and having the
entire window available for terminal text.

The `keybind` setting allows for using ++shift++ ++enter++ in terminal coding
harnesses for adding new lines to a message without sending it.

After applying all of this, we get a clean, semi-transparent, blurry terminal window:

![Configured Ghostty](configured-ghostty.png)

## A note on tmux

I use tmux for two main reasons:

1. Splits / panes
2. Persistent sessions

Splits are a great way to open sub-terminals with various things and navigate this using
the keyboard.

Sessions are great for organising different projects. And it's awesome that they persist
when quitting the terminal. If I accidentally quit the terminal, I can re-open it,
re-attach to my tmux session, and everything is still running like nothing happened.

I know there are a lot of alternatives to tmux nowadays, but I like the fact that I can
run it from any terminal I want, and even through SSH on remote servers if needed.

I won't go into detail about my config here because it doesn't really matter for the
look and feel of my Terminal setup for coding in C that much. But if you're interested
in the config, you can find it [here](https://github.com/vanderoost/dotfiles/blob/main/tmux/tmux.conf).

## Neovim

The rest of this article will be all about configuring Neovim, and make it work well for
programming in C.

This is what it looks like out of the box:

![Default Neovim](default-neovim.png)

Neovim is configured with Lua, the standard config file Neovim looks for when you open
it is located at `~/.config/nvim/init.lua`.

We could do the entire configuration in this single file, but I have organised my config
across five files. Then, in the main `init.lua`, I simply include all these configs:

```lua title="~/.config/nvim/init.lua"
require('options')
require('keymaps')
require('plugins')
require('lsp')
require('snippets')
```

The location of these files is `~/.config/nvim/lua/<name>.lua`. So my options would be
at `~/.config/nvim/lua/options.lua`. This `lua/` directory is a convention of Lua for
organising modules.

Let's take a closer look at each of these files.

## Neovim options

I like to keep things clean and minimal. The default layout looks pretty good, but the
two bottom lines are used for showing a bunch of status:

![Default Neovim status line](default-neovim-status-line.png)

We can gain an extra line of real estate by collapsing these two lines into one:

```lua
vim.o.laststatus = 0
```

The downside of this is that we don't see the file name anymore when we jump between
buffers. This can be a bit disorienting, but we can get this back with the following
line:

```lua
vim.opt.shortmess:remove('F')
```

Now everything is crammed into a single line:

![Compact Neovim status line](compact-neovim-status-line.png)

We just gained an extra line, but I'm going to sacrifice two columns on the left for
some status icons (linting and git status). If you don't do this, the entire screen will
jump when status icons appear, and jump back when they go away. I'd like to
permanently reserve this space using the following setting:

```lua
vim.o.signcolumn = 'yes'
```

By default, a tab character has a width of 8. I like to reduce this to 4 or even 2.
Lately I've been using 2, and it's growing on me. Also, I typically prefer that a tab
expands into spaces automatically. The following lines take care of this:

```lua
vim.o.shiftwidth = 2
vim.o.tabstop = 2
vim.o.expandtab = true
vim.o.breakindent = true
```

To make it more clear when a tab character is used or whether it's a bunch of spaces,
this can be made visible using the following options:

```lua
vim.o.list = true
vim.opt.listchars = { tab = '» ', trail = '·', nbsp = '␣' }
```

It also shows trailing whitespace, which is useful.

Neovim can automatically break long lines and split them into multiple lines. I like
using a width of 88. I started this habit while writing a lot of Python with the Black
formatter, which has this default line length of 88.

```lua
vim.o.textwidth = 88
```

When you move the cursor in Neovim and it's at the top or bottom of the view, Neovim
will automatically scroll. But I like to start scrolling a bit before the cursor reaches
all the way to the top or bottom. Also, when I use a trackpad and scroll, I like to only
move one line at a time. And when I scroll past a long line that's wrapped into multiple
lines, I want it to scroll smoothly. These settings take care of these scroll related
options:

```lua
vim.o.scrolloff = 4
vim.o.mousescroll = 'ver:1,hor:1' -- Way smoother scrolling
vim.o.smoothscroll = true -- Scroll wrapped lines line by line
```

Whenever I open the Neovim help pages, or a man page, it opens in a split window. To
make the split go to a more natural direction (right and below), use the following
options:

```lua
vim.o.splitright = true
vim.o.splitbelow = true
```

Neovim can store your undo history in an "undo file" to remember the undo history after
restarting Neovim. This has been really useful in my experience. To turn it on, use:

```lua
vim.o.undofile = true
```

You can see the location of undo files with `:set undodir?`

In order to copy and paste into the system clipboard, making it a lot easier to get text
in and out of Neovim, I use this setting:

```lua
vim.o.clipboard = 'unnamedplus' -- Use the system clipboard for yanking / pasting
```

Any popups that Neovim shows are sometimes hard to distinguish from the regular text.
This makes it a bit more clear, it adds a border with nice rounded corners around any
popups / windows:

```lua
vim.o.winborder = 'rounded'
```

When I'm editing header files, Neovim thinks that the `.h` files are C++. In order to
change this to C, you can use this line:

```lua
vim.g.c_syntax_for_h = true
```

In a bit we'll set up LSP (language server protocol) to add linting, autocomplete, and
autoformatting. But to make the autocomplete menu in Neovim behave a bit better I'm
adding this:

```lua
vim.o.completeopt = 'fuzzy,menuone,noinsert,popup'
```

There's a "feature" in Neovim that's quite annoying: When the cursor is on a comment in
normal mode, and you hit `o` or `O` to create a new line and enter edit mode, Neovim
automatically continues the comment. 9 out of 10 times I just want to write code, not an
extra line of comments. To stop being annoyed by this, we can use this autocommand:

```lua
vim.api.nvim_create_autocmd('FileType', {
  callback = function()
    vim.opt_local.formatoptions:remove('o')
  end,
})
```

It has to be an autocommand, because the `o` format option is set after the filetype is
known, so we have to remove it after this happens.

This next one is a nice feature that adds some visual feedback to yanking text, it
makes the text flash briefly when you yank, so you can see what you actually yanked:

```lua
vim.api.nvim_create_autocmd('TextYankPost', {
  callback = function()
    vim.hl.on_yank()
  end,
})
```

The final options file looks like this:

```lua title="~/.config/nvim/lua/options.lua"
vim.o.signcolumn = 'yes' -- Always on, so no jumping when gutter icons toggle
vim.o.laststatus = 0 -- Only one line of crap at the bottom instead of two
vim.opt.shortmess:remove('F') -- Show file name when switching buffers

vim.o.shiftwidth = 2
vim.o.tabstop = 2
vim.o.expandtab = true
vim.o.textwidth = 88 -- Inspired by Black
vim.o.breakindent = true -- Indent wrapped lines
vim.o.scrolloff = 4
vim.o.mousescroll = 'ver:1,hor:1' -- Way smoother scrolling
vim.o.smoothscroll = true -- Scroll wrapped lines line by line

vim.o.splitright = true
vim.o.splitbelow = true

vim.o.ignorecase = true
vim.o.smartcase = true

vim.o.undofile = true
vim.o.clipboard = 'unnamedplus' -- Use the system clipboard for yanking / pasting

vim.o.winborder = 'rounded'

vim.g.c_syntax_for_h = true -- For .h files use C syntax instead of C++

-- Show certain types of whitespace
vim.o.list = true
vim.opt.listchars = { tab = '» ', trail = '·', nbsp = '␣' }

-- fuzzy: Enable fuzzy-matching for completion candidates
-- menuone: Use the popup menu also when there is only one match
-- noinsert: Select the first match, but do not insert until we hit <C-y>
-- popup: Show extra information about the currently selected match
vim.o.completeopt = 'fuzzy,menuone,noinsert,popup'

-- When hitting o/O while on a comment line, don't continue the comment
vim.api.nvim_create_autocmd('FileType', {
  callback = function()
    vim.opt_local.formatoptions:remove('o')
  end,
})

vim.api.nvim_create_autocmd('TextYankPost', { -- Flash the yank
  callback = function()
    vim.hl.on_yank()
  end,
})
```

## Neovim keymaps

I prefer to stick to the default keymaps as much as possible. So I keep the
`keymaps.lua` file quite small.

Neovim has a special *leader* key that can be used for various keymappings. The default
leader key is ++\\++ but I like to use ++space++ as my leader key:

```lua
vim.g.mapleader = ' '
```

Often times I'm editing multiple files at the same time. The command `:wall` can be used
to write all modified buffers to disk at once. I do this quite often so I mapped
++control++ ++s++ to do this:


```lua
vim.keymap.set('n', '<C-S>', '<cmd>wall<CR>', { desc = 'Save all modified buffers' })
```

When doing a search for a word in a buffer, the search matches are all highlighted. This
is great, but when you're done with searching, they stay highlighted. So to quickly
clean this up I like to use ++Esc++ in normal mode:

```lua
vim.keymap.set('n', '<Esc>', '<cmd>nohlsearch<CR>', { desc = 'Clear search highlight' })
```

When pressing ++n++ and ++shift++ ++n++ to jump through search matches, you jump all
over the place. To stay more focused, I like to keep the cursor in the center of the
screen. These two mappings help with that:

```lua
vim.keymap.set('n', 'n', 'nzz', { desc = 'Centered cursor while jumping next' })
vim.keymap.set('n', 'N', 'Nzz', { desc = 'Centered cursor while jumping prev' })
```

With ++shift++ ++j++ you join the next line with the current one. Normally, the cursor
jumps to the end of the current line when you do this. I prefer to keep my cursor where
it is when I join lines, so I'm using the `z` register to create a mark, join the line,
and jump back to the mark, to keep the cursor where it is:

```lua
vim.keymap.set('n', 'J', 'mzJ`z', { desc = 'Keep cursor location while joining lines' })
```

I often want to change all the occurrences of a certain word to something else. This
keymap allows you to press ++c++ ++shift++ ++8++, make the change, and
then hit ++period++ to jump to all other occurrences and automatically apply the change:

```lua
vim.keymap.set('n', 'c*', '*Ncgn', { desc = 'Change all occurrences of a word' })
```

When you select a line, sometimes you just want to move the entire selection up or down
in the file. I've mapped ++shift++ ++j++ and ++shift++ ++k++ to do this:

```lua
vim.keymap.set('v', 'J', ":m '>+1<CR>gv=gv", { desc = 'Move selected lines down' })
vim.keymap.set('v', 'K', ":m '<-2<CR>gv=gv", { desc = 'Move selected lines up' })
```

Neovim is quite well integrated with Make. So there is a `:make` command you can run
that will run the Makefile and typically this will compile your code. When there are
warnings or errors from the compiler, they will automatically be added to the Quickfix
list, which allows you to jump straight to the file and line and fix the issues. I
really like that workflow, so to make it faster to run `:make` I've added this keymap:

```lua
vim.keymap.set('n', '<leader>m', '<cmd>make<CR>', { desc = 'Run [m]ake' })
```

Finally, I've added this keymap to make sure I'm not accepting an autocomplete option
with ++enter++. I already use the default Vim convention of accepting with ++ctrl++
++y++ so when I press ++enter++ while the autocomplete menu is open, I just want to
create a new line:

```lua
vim.keymap.set(
  'i',
  '<CR>',
  function()
    return vim.fn.pumvisible() == 1 and '<C-e><CR>' or '<CR>'
  end,
  { expr = true, desc = "Don't accept autocompletes when trying to enter a new line" }
)
```

## LSP

The language server protocol (LSP) was introduced by VS Code. It allows a code editor to
give you a lot of intelligent tooling like linting and autocomplete, without having to
implement this for all the languages. Instead, you install a *Language Server* for a
specific language that supports a common *Protocol* to talk to the code editor. This
allows you to improve your code editor in a modular way, for just the languages you
need.

Neovim has been getting a lot better support for LSP. As I'm writing this article in
Neovim 0.12, you don't even need plugins to get LSP functionality.

I'm going to add support for the LSP `clangd` which comes preinstalled in macOS 27, but
you can install it using most package managers.

To configure this, I'm going to use a dedicated file `lsp.lua`.

The first step is to enable the `clangd` LSP:

```lua
vim.lsp.enable({ 'clangd' })
```

If you open a `.c` file now, it's not really doing anything yet. Besides *enabling* it,
we also have to *configure* each LSP. This is easy enough:

```lua
vim.lsp.config['clangd'] = {
  cmd = { 'clangd' },
  filetypes = { 'c' },
  root_markers = { 'Makefile', '.git', 'compile_flags.txt' },
}
```

We add an entry into the `vim.lsp.config` dictionary, called `clangd`. We tell Neovim
which command to run with `cmd`, which `filetypes` it should be enabled on, and tell
`clangd` how it can detect the root of the project with `root_markers`.

Alternatively this can be configured in a separate file, because Neovim has a convention
to look inside the `lsp/` directory for LSP configuration files. The name
of the file is simply the name of the LSP server, and you `return` the config:

```lua title="~/.config/nvim/lsp/clangd.lua"
return {
  cmd = { 'clangd' },
  filetypes = { 'c' },
  root_markers = { 'Makefile', '.git', 'compile_flags.txt' },
}
```

Now, linting is working. When we open a `.c` file that has bugs, we see a bunch of
warnings:

![Default LSP diagnostics](default-lsp-diagnostics.png)

I'd like to tweak the way this is shown a little bit by turning the letters into unicode
dot characters. And also, when I'm jumping between these *diagnostics* I'd like a little
popup to tell me what the warning actually is about:

```lua
vim.diagnostic.config({
  signs = { text = { ERROR = '●', WARN = '●', INFO = '●', HINT = '●' } },
  jump = {
    on_jump = function(_, bufnr) -- Show the diagnostic modal when jumping with ]d / [d
      vim.diagnostic.open_float({ bufnr = bufnr, scope = 'cursor', focus = false })
    end,
  },
})
```

Now the diagnostics look like this, and after jumping to diagnostics with
++bracket-right++ ++d++ or ++bracket-left++ ++d++ you see a little popup:

![Styled LSP diagnostics](styled-lsp-diagnostics.png)

For autocomplete and auto formatting, we will set up a big autocmd that runs when the
LSP attaches to Neovim:

```lua
vim.api.nvim_create_autocmd('LspAttach', {
  callback = function(args)

    -- Setup autocomplete and auto formatting here

  end,
})
```

Let's start by adding autocomplete. We need to figure out the LSP client first
(`clangd`), and then check if this client supports *completion*. If it does, we modify
the `triggerCharacters` and I'm just adding the entire alphabet, both uppercase and
lowercase, plus an underscore. I want these trigger characters to auto-trigger the
autocomplete menu, so I set `autotrigger` to `true`.

```lua hl_lines="3 5-17"
vim.api.nvim_create_autocmd('LspAttach', {
  callback = function(args)
    local client = assert(vim.lsp.get_client_by_id(args.data.client_id))

    if client:supports_method('textDocument/completion') then
      local provider = assert(client.server_capabilities.completionProvider)
      local chars = provider.triggerCharacters or {}

      for c in ('ABCDEFGHIJKLMNOPQRSTUVWXYZ_abcdefghijklmnopqrstuvwxyz'):gmatch('.') do
        if not vim.list_contains(chars, c) then
          table.insert(chars, c)
        end
      end

      provider.triggerCharacters = chars
      vim.lsp.completion.enable(true, client.id, args.buf, { autotrigger = true })
    end
  end,
})
```

Lastly I want my code to be formatted when I save. This reduces the amount of decisions
I have to make, I'm not wasting energy on making formatting decisions and just focus on
the logic:

```lua hl_lines="19-24"
vim.api.nvim_create_autocmd('LspAttach', {
  callback = function(args)
    local client = assert(vim.lsp.get_client_by_id(args.data.client_id))

    if client:supports_method('textDocument/completion') then
      local provider = assert(client.server_capabilities.completionProvider)
      local chars = provider.triggerCharacters or {}

      for c in ('ABCDEFGHIJKLMNOPQRSTUVWXYZ_abcdefghijklmnopqrstuvwxyz'):gmatch('.') do
        if not vim.list_contains(chars, c) then
          table.insert(chars, c)
        end
      end

      provider.triggerCharacters = chars
      vim.lsp.completion.enable(true, client.id, args.buf, { autotrigger = true })
    end

    if client:supports_method('textDocument/formatting') then
      vim.api.nvim_create_autocmd('BufWritePre', {
        buffer = args.buf,
        callback = function() vim.lsp.buf.format { bufnr = args.buf, id = client.id } end,
      })
    end
  end,
})
```

## Plugins

I want to add a couple of plugins, just to add a bit of extra functionality to
Neovim which I like:

- Tokyonight
- Oil
- Treesitter
- Telescope
- Gitsigns

Neovim has built-in plugin support, so we don't need a plugin that manages the plugins.
We simply pass it the GitHub URLs, and it pulls in everything for us. This is a new file
`~/.config/nvim/lua/plugins.lua`:

```lua
vim.pack.add({
  'https://github.com/folke/tokyonight.nvim',
  'https://github.com/stevearc/oil.nvim',
  'https://github.com/nvim-treesitter/nvim-treesitter',
  'https://github.com/nvim-telescope/telescope.nvim',
  'https://github.com/nvim-lua/plenary.nvim',
  'https://github.com/lewis6991/gitsigns.nvim',
})
```

There's this extra one `plenary.nvim`, this is currently a dependency of Telescope, so
we have to add it. I believe Telescope has plans to remove this as a dependency in the
near future.

## Tokyonight

This is not really a plugin that adds any new functionality, but it's just the color
scheme. I've set up Ghostty with Tokyonight as well, so to align all colors, I'm
setting up Neovim with it too:

```lua
require('tokyonight').setup({
  style = 'night',
  transparent = true,
  styles = { floats = 'transparent' },
})
vim.cmd.colorscheme('tokyonight')
```

Since I use transparency in Ghostty, setting `transparent` to `true` and also for
"floats" (floating windows) makes everything look good.

Here's the before and after:

![Default Neovim color scheme](default-neovim-colorscheme.png)
![Tokyonight Neovim color scheme](tokyonight-neovim-colorscheme.png)

## Oil

Oil is my file explorer of choice. It kind of looks like a stripped down version of the
default netrw explorer, but the awesome thing about Oil is that the file browser is
editable like any buffer. This allows you to make new files, directories, delete and
rename in "Vim mode".

Here's how I set it up:

```lua
require('oil').setup({
  delete_to_trash = true,
  skip_confirm_for_simple_edits = true,
  keymaps = { ['<C-s>'] = false },
})
vim.keymap.set('n', '-', '<cmd>Oil<CR>', { desc = 'Open parent directory' })
```

There's a default Oil keymap ++ctrl++ ++s++ that I'm turning off here. By default it
splits the window. Since I already mapped this to write all changes to disk with
`:wall`, I'd like to keep that functionality without Oil overriding it.

I also add a new keymap in normal mode ++minus++, which opens the directory of the
current open file.

## Treesitter

Treesitter adds more insight about the syntax of the code, which helps a lot with syntax
highlighting, among other things.

C code already looks good out of the box in Neovim. But for example a Makefile looks
quite bad with Tokyonight:

![Makefile syntax highlighting before Treesitter](makefile-syntax-highlighting-before-treesitter.png)

So after configuring Treesitter for `make` and `bash` (for correctly highlighting bash
inside Makefiles) it looks a lot better:

```lua
require('nvim-treesitter').install({ 'make', 'bash' })
vim.api.nvim_create_autocmd('FileType', {
  callback = function()
    pcall(vim.treesitter.start)
  end,
})
```

![Makefile syntax highlighting after Treesitter](makefile-syntax-highlighting-after-treesitter.png)

## Telescope

Telescope adds a great fuzzy search popup window allowing you to search all kinds of
stuff. I use it mainly to navigate files by fuzzy searching filenames in the codebase.
You can also use it as "grep" by searching for text in files. And beyond that there are
many other things you can search with it: help documentation, man pages, open buffers,
etc.

Here's the setup:

```lua
local builtin = require('telescope.builtin')
vim.keymap.set('n', '<leader><leader>', builtin.buffers, { desc = 'Search buffers' })
vim.keymap.set('n', '<leader>sf', builtin.find_files, { desc = '[S]earch [F]iles' })
vim.keymap.set('n', '<leader>sg', builtin.live_grep, { desc = '[S]earch with [G]rep' })
vim.keymap.set('n', '<leader>sh', builtin.help_tags, { desc = '[S]earch [H]elp' })
vim.keymap.set('n', '<leader>sm', function()
  builtin.man_pages({
    sections = { 'ALL' },
    -- Way faster than the default
    man_cmd = {
      'sh',
      '-c',
      [[s=123; manpath -q | tr : '\n' | while read -r d; do ls -f "$d"/man[$s] 2>/dev/null; done | sed -n "s/\.\([$s]\)\$/(\1) - /p" | sort -u]],
    },
  })
end, { desc = '[S]earch [M]an pages' })
```

Most of this stuff is just setting up keymaps for triggering Telescope. I could add
these to the `keymaps.lua` file, but I prefer to keep them near the plugin in question
like this.

The last one is kind of a customized function for searching manpages. I found the
default behaviour both slow and giving me bad results. So instead I made this one-liner
that uses `manpath` to create a list of available man pages that Telescope then can
search through.

## Gitsigns

At the start, we made some space in the *signcolumn*. This allows the LSP to put
diagnostic warnings and errors (linting). But it also allows this plugin Gitsigns to add
a subtle line on the left showing when lines were added, modified, or removed.

It's very subtle, but useful to get a sense of which lines were new at a quick glance:

![Neovim Gitsigns](neovim-gitsigns.png)

## Snippets

Neovim already supports snippet functionality. But the actual snippets themselves come
from language servers.

However, with a small helper and a custom keymap, we can trigger our own snippets
without requiring any plugins.

This is the custom keymap and function that expands a snippet:

```lua title="~/.config/nvim/lua/snippets.lua"
vim.keymap.set('i', '<C-j>', function()
  local col = vim.fn.col('.') - 1
  local word = vim.api.nvim_get_current_line():sub(1, col):match('[%w_]+$')
  local body = word and (snippets[vim.bo.filetype] or {})[word]

  if not body then
    return
  end

  if type(body) == 'function' then
    body = body()
  end

  local line = vim.fn.line('.') - 1
  vim.api.nvim_buf_set_text(0, line, col - #word, line, col, {})
  vim.snippet.expand(body)
end, { desc = 'Expand snippet' })
```

It needs a Lua table called `snippets`, defined in the same file. It looks for the
buffer filetype, so we can specify snippets specific to the language we're working in.
Then it tries to find the word we're typing, and uses that as the snippet key.

When it finds a snippet body, it uses the built-in `vim.snippet.expand()` function.

Here are a couple of C snippets I use often:

```lua title="~/.config/nvim/lua/snippets.lua"
local snippets = {
  c = {
    ['for'] = 'for (size_t $1 = 0; $1 < $2; ++$1) {\n\t$0\n}',
    ['guard'] = function()
      local stem = vim.fn.expand('%:t:r'):gsub('[^%w]', '_'):upper()
      return ('#ifndef %s_H\n#define %s_H\n\n$0\n\n#endif // %s_H'):format(
        stem,
        stem,
        stem
      )
    end,
    ['if'] = 'if ($1) {\n\t$0\n}',
    ['main'] = 'int main(void) {\n\t$0\n\n\treturn 0;\n}',
  },
}
```

The snippets syntax is quite straightforward. When the snippet is expanded, it just
enters the body text. The dollar sign variable allows us to jump to certain locations of
the snippet body to quickly enter some variable text.

---

That's it, there are definitely more customizations you can do. In my own config I will
have some minimal additional config for other languages I'd like to support, but
everything covered in this article gives you a very solid setup for coding C in 2027.
