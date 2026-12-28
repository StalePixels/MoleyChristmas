-- What the tests on the Next share. A test starts with
--   if STARTED then return end STARTED = true   L = dofile(os.getenv("MOLEY_LIB"))
local L = { frame = 0 }
local m = manager.machine
L.cpu = m.devices[":maincpu"]
L.mem = L.cpu.spaces["program"]
L.io = L.cpu.spaces["io"]
L.sym = {}
for line in io.lines(os.getenv("MOLEY_MAP")) do
    local n, a = line:match("^_([%w_]+)%s+= %$(%x+) ; addr")
    if n then L.sym[n] = tonumber(a, 16) & 0xFFFF end
end
function L.env(n) return tonumber(os.getenv("MOLEY_" .. n) or "0") end
-- Variables in main memory, and the fields of the state.
function L.get(n, o) return L.mem:read_u8(L.sym[n] + (o or 0)) end
function L.put(n, o, v) L.mem:write_u8(L.sym[n] + o, v) end
L.at = {}
for n, o in os.getenv("MOLEY_OFFSETS"):gmatch("([%w_]+)=(%d+)") do L.at[n] = tonumber(o) end
function L.st(n, o) return L.get("st", L.at[n] + (o or 0)) end
function L.st_put(n, v, o) L.put("st", L.at[n] + (o or 0), v) end
function L.raw(n, count)
    local t = {}
    for i = 0, count - 1 do t[i + 1] = string.char(L.get(n, i)) end
    return table.concat(t)
end
local field = {}
for _, p in pairs(m.ioport.ports) do
    for n, f in pairs(p.fields) do
        local k = n:lower():match("^(%w+)")
        if k and p.tag:match("LINE") and not field[k] then field[k] = f end
    end
end
function L.key(k, down) if field[k] then field[k]:set_value(down and 1 or 0) else print("no key " .. k) end end
-- Calls f in every frame, and keeps the notifier alive.
function L.each(f)
    NOTE = emu.add_machine_frame_notifier(function() L.frame = L.frame + 1 f(L.frame) end)
end
-- Calls f each time the view has a new picture.
function L.pass(f)
    local a = L.sym.ready
    PASS = L.mem:install_write_tap(a, a, "ready", function(_, v) if v == 1 then f() end end)
end
-- Bytes of the machine's RAM. Page p starts at 0x40000 + p * 0x2000.
local ram = emu.item(m.devices[":ram"].items["0/m_pointer"])
function L.ram(at, n) return ram:read_block(at, n) end
function L.page(p, at, n) return L.ram(0x40000 + p * 0x2000 + at, n) end
function L.snap() m.video:snapshot() end
function L.stop() m:exit() end
return L
