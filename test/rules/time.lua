-- Runs the original in a 128K Spectrum in MAME, and logs how many T-states each pass
-- of its main loop takes, room by room. time.sh starts it.
-- MOLEY_TAP is the tape, MOLEY_LOG the log, MOLEY_KEYS the input byte, MOLEY_MUSIC 1 for the AY.
local m = manager.machine
local cpu = m.devices[":maincpu"]
local mem = cpu.spaces["program"]
local out = assert(io.open(os.getenv("MOLEY_LOG"), "w"))
local f = assert(io.open(os.getenv("MOLEY_TAP"), "rb"))
local tap = f:read("a") f:close()
local keys = tonumber(os.getenv("MOLEY_KEYS") or "0")
local CLOCK = 3546900
local PASSES = 60
local function put(a, at, n) for i = 0, n - 1 do mem:write_u8(a + i, tap:byte(at + i + 1)) end end
local function bytes(a, s) for v in s:gmatch("%x%x") do mem:write_u8(a, tonumber(v, 16)) a = a + 1 end end
local state, frames, pass, room, t0 = 0, 0, 0, -1, 0
taps = {}
taps[1] = emu.add_machine_frame_notifier(function()
    frames = frames + 1
    if state == 0 and frames == 100 then
        state = 1
        put(0x6000, 560, 40960)
        bytes(0xa0ce, "afd3fe3205 81c9")                                -- no title
        bytes(0x915f, string.format("3e%02xc9", keys))                  -- the input
        bytes(0x828f, "c3005b")                                         -- the change of room
        bytes(0x5b00, "3aff5bb7ca2b823d47af32ff5b78cd4a85c32b82")
        mem:write_u8(0x5bff, 0)
        if os.getenv("MOLEY_MUSIC") == "0" then bytes(0x8157, "18") end -- as on a 48K
        cpu.state["SP"].value = 0x5e00
        cpu.state["IFF1"].value = 0 cpu.state["IFF2"].value = 0
        cpu.state["PC"].value = 0x8100
    end
end)
taps[2] = mem:install_read_tap(0x822b, 0x822c, "loop", function(a, d)
    if state ~= 1 or cpu.state["PC"].value ~= a then return end
    local t = m.time:as_double() * CLOCK
    if a == 0x822c then t0 = t return end
    if pass > 0 then out:write(string.format("%d %d %.0f\n", mem:read_u8(0x8107), pass, t - t0)) end
    pass = pass + 1
    mem:write_u8(0x810d, 0x7f) mem:write_u8(0x810c, 5)
    if pass > PASSES or room < 0 then
        room = room + 1 pass = 0
        if room == 6 then out:close() state = 2 m:exit() return end
        mem:write_u8(0x5bff, room + 1)
        mem:write_u8(0x8121, 0x28) mem:write_u8(0x8122, room == 5 and 0x70 or 0x38) mem:write_u8(0x811c, 0)
    end
end)
