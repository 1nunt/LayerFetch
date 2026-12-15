-- LayerFetch WezTerm configuration. Layer is REQUIRED.
local wezterm = require 'wezterm'
local home = os.getenv('USERPROFILE') or ''
local data = (os.getenv('LOCALAPPDATA') or (home .. '/AppData/Local')) .. '/LayerFetch'
local python = data .. '/.venv/Scripts/python.exe'
local root = wezterm.config_dir .. '/..' -- config/ is nested below repository root
local shell = os.getenv('LAYERFETCH_SHELL') or 'powershell'
local panel_rows = tonumber(os.getenv('LAYERFETCH_PANEL_ROWS')) or 15
local shell_args = shell == 'cmd' and {'cmd.exe','/Q'} or {'powershell.exe','-NoLogo'}
local last_tag = ''

wezterm.on('gui-startup', function()
  local tab, pane, window = wezterm.mux.spawn_window{args=shell_args}
  pane:split{direction='Top',size=panel_rows,args={python,'-m','src.monitor'},cwd=root}
  pane:activate()
end)

wezterm.on('update-status', function(window, pane)
  local f = io.open(data .. '/theme.json','r')
  if not f then return end
  local raw = f:read('*a')
  f:close()
  local ok, theme = pcall(wezterm.json_parse, raw)
  if not ok or type(theme) ~= 'table' then return end
  local a, b, c = theme.accent, theme.foreground, theme.background
  if not a or not b or not c then return end
  local visible = #window:active_tab():panes() > 1
  local tag = tostring(window:window_id()) .. tostring(theme.portrait) .. tostring(visible) .. raw
  if tag == last_tag then return end
  local opts = window:get_config_overrides() or {}
  opts.colors = {foreground=b,background=c,cursor_bg=a,cursor_fg=c,selection_bg=a,selection_fg=c}
  opts.background = {{source={Color=c},width='100%',height='100%'}}
  if visible and theme.portrait then
    table.insert(opts.background,{
      source={File=theme.portrait},width='24cell',height='11cell',
      horizontal_offset='3cell',vertical_offset='2.3cell',
      repeat_x='NoRepeat'
    })
  end
  window:set_config_overrides(opts)
  last_tag = tag
end)

return {
  default_prog = shell_args,
  front_end='Software',
  initial_cols=104,initial_rows=31,font_size=11,
  status_update_interval=800,
  inactive_pane_hsb={brightness=1,saturation=1,hue=1},
  hide_tab_bar_if_only_one_tab=true,
  window_padding={left=12,right=12,top=10,bottom=8},
  colors={background='#111116',foreground='#edeaf0'}
}
