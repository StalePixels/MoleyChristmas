-- Plays with random keys, goes to random rooms, and logs for each picture the keys, the random
-- numbers since the last one, and the state. lockstep.py reads the log.
--   MOLEY_LOG  MOLEY_PASSES  MOLEY_SEED  MOLEY_STATE (its size)
if STARTED then return end
STARTED = true
L = dofile(os.getenv("MOLEY_LIB"))
local log = assert(io.open(os.getenv("MOLEY_LOG"), "wb"))
math.randomseed(L.env("SEED"))
local KEYS = { x = 1, z = 2, k = 4, o = 8, space = 16 }
local turn, lives, passes = 0, 5, -1
local r, n, held, now, playing = {}, 0, 0, 0, false
local at = L.sym.refresh + 5
R = L.mem:install_read_tap(at, at, "refresh", function()
    if L.cpu.state["PC"].value == at then r[#r + 1] = string.char(L.cpu.state["HL"].value & 0xFF) end
end)
L.pass(function()
    if not playing then return end
    n = n + 1
    local poked = 0
    -- not while a lost life shows: the rest of that pass is still to come
    local lost = L.st("lives") ~= lives or L.st("passes") == passes
    lives, passes = L.st("lives"), L.st("passes")
    if not lost then turn = turn + 1 end
    if lost then
    elseif turn % 40 == 0 then                             -- to another room, by a life with no energy
        L.st_put("room", math.random(0, 5)) L.st_put("energy", 0x80) L.st_put("lives", 5) poked = 1
    elseif turn % 40 == 20 and L.st("room") < 6 then   -- to another place
        L.st_put("things", math.random(4, 118) * 2) L.st_put("things", math.random(1, 14) * 8, 1)
        L.st_put("mode", 0) L.st_put("timer", 0) poked = 1
    elseif turn % 40 == 30 then
        for i = 0, 7 do L.st_put("items", 0, 3 * i + 2) end
        L.st_put("items_left", 0) poked = 1
    end
    if poked == 1 then lives = L.st("lives") end
    log:write(string.char(poked, now, #r & 255), table.concat(r):sub(1, 64), string.rep("\0", 64 - math.min(64, #r)), L.raw("st", L.env("STATE")))
    r = {}
    held = held - 1
    if held < 0 then
        held = math.random(1, 25)
        now = ({ 0, 1, 2, 17, 18, 16, 8, 4, 9, 10, 1, 2 })[math.random(12)]
        for k, v in pairs(KEYS) do L.key(k, now & v ~= 0) end
    end
    if n >= L.env("PASSES") then log:close() playing = false L.stop() end
end)
L.each(function(f)
    if playing then return end
    if f > 600 then L.key("space", f % 20 < 10) end
    if L.st("lives") == 5 then playing = true L.key("space", false) end
end)
