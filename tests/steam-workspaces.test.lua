-- tests/steam-workspaces.test.lua

local laptop = { name = "eDP-1", first = 1 }
local external = { name = "HDMI-A-1", first = 51 }

local function desktop()
  local state = { windows = {}, moves = {}, timers = {}, handlers = {}, active_monitor = external }
  local sequence = 0
  local function get_window(selector)
    for _, window in ipairs(state.windows) do
      if "address:" .. window.address == selector then return window end
    end
  end
  local hl = {
    get_windows = function() return state.windows end,
    get_window = get_window,
    get_active_monitor = function() return state.active_monitor end,
    on = function(event, callback) state.handlers[event] = callback end,
    timer = function(callback) table.insert(state.timers, callback) end,
    dsp = { window = { move = function(arguments) return arguments end } },
    dispatch = function(arguments)
      table.insert(state.moves, arguments)
      get_window(arguments.window).workspace = { id = tonumber(arguments.workspace) }
    end,
  }
  local o = {
    window = function() end,
    workspaces = { workspace_id = function(monitor, slot) return monitor.first + slot - 1 end },
  }
  local environment = setmetatable({ hl = hl, o = o }, { __index = _G })
  function state.reload()
    state.handlers = {}
    assert(loadfile("config/hypr/steam-workspaces.lua", "t", environment))()
  end
  function state.open(class, monitor, workspace, properties)
    sequence = sequence + 1
    monitor = monitor or external
    local window = {
      address = tostring(sequence), class = class, initial_class = class, title = "",
      monitor = monitor, workspace = { id = workspace or monitor.first + 2 }, mapped = true,
    }
    for key, value in pairs(properties or {}) do window[key] = value end
    table.insert(state.windows, window)
    state.handlers["window.open"](window)
    return window
  end
  function state.close(window)
    state.handlers["window.close"](window)
    for index, other in ipairs(state.windows) do
      if other == window then table.remove(state.windows, index); break end
    end
  end
  function state.flush()
    local pending = state.timers
    state.timers = {}
    for _, callback in ipairs(pending) do callback() end
  end
  state.reload()
  return state
end

local passed = 0
local function test(name, run)
  local ok, failure = pcall(run)
  if not ok then error(name .. ": " .. tostring(failure)) end
  passed = passed + 1
  print("PASS " .. name)
end

test("Steam is silent and Dota follows each monitor's own slots", function()
  for _, monitor in ipairs({ laptop, external }) do
    for _, class in ipairs({ "steam_app_570", "dota2", "Dota 2" }) do
      local state = desktop()
      local steam = state.open("Steam", monitor)
      local friends = state.open("steamwebhelper", monitor)
      local dota = state.open(class, monitor)
      assert(steam.workspace.id == monitor.first)
      assert(friends.workspace.id == monitor.first)
      assert(dota.workspace.id == monitor.first + 1)
      assert(#state.moves == 3)
      assert(state.moves[1].follow == false and state.moves[2].follow == false)
      assert(state.moves[3].follow == true)
    end
  end
end)

test("either occupied destination blocks the session until all related windows close", function()
  for _, slot in ipairs({ 1, 2 }) do
    local state = desktop()
    local blocker = state.open("foot", external, external.first + slot - 1)
    local steam = state.open("steam")
    state.close(blocker)
    local dota = state.open("dota2")
    assert(steam.workspace.id == 53 and dota.workspace.id == 53)
    assert(#state.moves == 0)
    state.close(steam)
    state.close(dota)
    assert(state.open("steam").workspace.id == 51)
  end
end)

test("an unrelated app taking a destination stops further routing", function()
  local state = desktop()
  state.open("steam")
  state.open("foot", external, 52)
  assert(state.open("dota2").workspace.id == 53)
  assert(#state.moves == 1)
end)

test("sessions and occupancy checks are independent between monitors", function()
  local state = desktop()
  state.open("foot", laptop, 1)
  assert(state.open("steam", laptop).workspace.id == 3)
  assert(state.open("steam", external).workspace.id == 51)
  assert(state.open("dota2", external).workspace.id == 52)
end)

test("updater variants use the launching monitor even when both slots are occupied", function()
  for _, properties in ipairs({
    { class = "SteamUpdater" },
    { class = "", title = "Steam", xwayland = true },
    { class = "steamwebhelper", title = "Updating Steam...", xwayland = true },
    { class = "steam", title = " Installing Steam… ", xwayland = true },
    { class = "", title = "Changed", initial_title = "Updating Steam", xwayland = true },
  }) do
    local state = desktop()
    state.open("foot", external, 51)
    state.open("foot", external, 52)
    local updater = state.open(properties.class, external, 53, properties)
    assert(updater.workspace.id == 51)
    assert(#state.moves == 1 and state.moves[1].follow == false)
  end
end)

test("manual moves survive title changes and delayed metadata checks", function()
  local state = desktop()
  local steam = state.open("steam")
  steam.workspace = { id = 55 }
  steam.title = "Friends List"
  state.handlers["window.title"](steam)
  state.flush()
  assert(steam.workspace.id == 55 and #state.moves == 1)
end)

test("unidentified windows can acquire their Steam class after mapping", function()
  local state = desktop()
  local steam = state.open("")
  assert(#state.moves == 0)
  steam.class = "steam"
  state.handlers["window.class"](steam)
  state.flush()
  assert(steam.workspace.id == 51 and #state.moves == 1)
end)

test("a blocked client can become an updater once without overriding later moves", function()
  local state = desktop()
  state.open("foot", external, 51)
  local steam = state.open("steam", external, 53, { xwayland = true })
  assert(#state.moves == 0)
  steam.title = "Updating Steam..."
  state.handlers["window.title"](steam)
  assert(steam.workspace.id == 51)
  steam.workspace = { id = 55 }
  state.handlers["window.title"](steam)
  state.flush()
  assert(steam.workspace.id == 55 and #state.moves == 1)
end)

test("reload preserves every already open window", function()
  local state = desktop()
  local steam = state.open("steam")
  steam.workspace = { id = 55 }
  state.reload()
  steam.title = "Updating Steam..."
  steam.xwayland = true
  state.handlers["window.title"](steam)
  state.handlers["window.class"](steam)
  assert(steam.workspace.id == 55 and #state.moves == 1)
end)

test("other games and unrelated Steam-titled applications are unaffected", function()
  local state = desktop()
  for _, class in ipairs({ "steam_app_730", "org.example.steam", "foot" }) do
    assert(state.open(class, external, 53, { title = "Steam", xwayland = true }).workspace.id == 53)
  end
  assert(#state.moves == 0)
end)

test("mapping retries use current windows and tolerate closed windows", function()
  local state = desktop()
  local steam = state.open("steam", external, 53, { mapped = false })
  assert(#state.moves == 0)
  steam.mapped = true
  state.flush()
  assert(steam.workspace.id == 51)
  local unknown = state.open("")
  state.close(unknown)
  state.flush()
  assert(#state.moves == 1)
end)

print(string.format("%d Steam/Dota workspace checks passed.", passed))
