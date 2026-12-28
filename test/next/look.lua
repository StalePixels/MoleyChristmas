-- Takes pictures of the program, to look at.
--   MOLEY_AT    frames of the pictures, "700 900"
--   MOLEY_KEYS  "FRAME:KEY:FRAMES ..."
--   MOLEY_TOUR  "FRAME:ROOM:X:Y ...": goes to a room, and puts Monty there
--   MOLEY_POKES "FRAME:NAME+OFFSET=VALUE ...": writes a field of the state
-- All numbers are decimal.
if STARTED then return end
STARTED = true
L = dofile(os.getenv("MOLEY_LIB"))
local at, tour, keys, pokes = {}, {}, {}, {}
for v in (os.getenv("MOLEY_AT") or ""):gmatch("%d+") do at[tonumber(v)] = true end
for f, r, x, y in (os.getenv("MOLEY_TOUR") or ""):gmatch("(%d+):(%d+):(%d+):(%d+)") do tour[tonumber(f)] = { tonumber(r), tonumber(x), tonumber(y) } end
for f, k, n in (os.getenv("MOLEY_KEYS") or ""):gmatch("(%d+):(%w+):(%d+)") do keys[#keys + 1] = { tonumber(f), k, tonumber(n) } end
for f, n, o, v in (os.getenv("MOLEY_POKES") or ""):gmatch("(%d+):([%w_]+)%+(%d+)=(%d+)") do pokes[#pokes + 1] = { tonumber(f), n, tonumber(o), tonumber(v) } end
-- A life that is lost for no energy starts the room again, whatever room the state has by then.
local place, wait
L.pass(function()
    if not place then return end
    wait = wait - 1
    if L.st("room") == place[1] and L.st("energy") < 0x80 and wait < 0 then
        L.st_put("things", place[2]) L.st_put("things", place[3], 1) L.st_put("mode", 0) L.st_put("timer", 0)
        place = nil
    end
end)
L.each(function(f)
    if tour[f] then place, wait = tour[f], 3 L.st_put("room", place[1]) L.st_put("energy", 0x80) L.st_put("lives", 5) end
    for _, k in ipairs(keys) do
        if f == k[1] then L.key(k[2], true) elseif f == k[1] + k[3] then L.key(k[2], false) end
    end
    for _, p in ipairs(pokes) do if f == p[1] then L.st_put(p[2], p[4], p[3]) end end
    if at[f] then
        L.snap()
        print(string.format("look %d: pc %04x ticks %d late %d room %d mode %d x %d y %d energy %d lives %d", f, L.cpu.state["PC"].value,
            L.get("ticks"), L.get("late"), L.st("room"), L.st("mode"), L.st("things"), L.st("things", 1), L.st("energy"), L.st("lives")))
    end
end)
