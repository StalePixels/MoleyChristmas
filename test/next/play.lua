-- Goes through a whole game: the title, the last moment of each room, the ending, the title.
-- The rules do each step from room to room; this only brings Monty and the things there.
if STARTED then return end
STARTED = true
L = dofile(os.getenv("MOLEY_LIB"))
local function monty(x, y) L.st_put("things", x) L.st_put("things", y, 1) L.st_put("mode", 0) L.st_put("timer", 0) end
local function thing(n, x, y, p) L.st_put("things", x, 4 * n) L.st_put("things", y, 4 * n + 1) if p then L.st_put("things", p, 4 * n + 2) end end
local function all_taken() for i = 0, 7 do L.st_put("items", 0, 3 * i + 2) end L.st_put("items_left", 0) end
local last = {
    [0] = function() all_taken() monty(0xD8, 0x70) thing(6, 0xE0, 0x78, 0x1C) end,
    [1] = function() all_taken() L.st_put("reels_go", 0x64) monty(0xE4, 0x38) thing(2, 0xEC, 0x3C) end,
    [2] = function() L.st_put("reel", 1) monty(0xD0, 0x60) thing(4, 0xDC, 0x70, 0x24) thing(5, 0xDC, 0x60, 0x24) end,
    [3] = function() monty(0xEC, 0x78) end,
    [4] = function() all_taken() L.st_put("copies_go", 50) monty(0xB8, 0x30) end,
    [5] = function() L.st_put("carrying", 1) monty(0xD0, 0x28) thing(7, 0xD0, 0x26, 0x27) end
}
local n, room, seen, ended, playing = 0, -1, {}, nil, false
L.pass(function()
    if not playing then return end
    if L.st("room") ~= room then room, n = L.st("room"), 0 seen[#seen + 1] = room end
    n = n + 1
    if n == 20 then last[room]() end
    if L.st("score") + 256 * L.st("score", 1) >= 3000 then ended, playing = L.frame, false end
end)
L.each(function(f)
    if not ended then
        if not playing and f > 500 then L.key("space", f % 20 < 10) end
        if not playing and L.st("lives") == 5 then playing = true L.key("space", false) end
        if f == 2400 then print("play: stopped in room " .. room) L.stop() end
        return
    end
    if f == ended + 200 then L.key("x", true) print("play: layer at the ending " .. L.get("show", L.env("LAYER"))) end
    if f == ended + 210 then L.key("x", false) end
    if f == ended + 260 then L.key("space", true) end
    if f == ended + 330 then
        L.key("space", false)
        print(string.format("play: rooms %s, score %d, then a new game with lives %d, high score %d", table.concat(seen, " "),
            L.st("score") + 256 * L.st("score", 1), L.st("lives"), L.st("high") + 256 * L.st("high", 1)))
        L.stop()
    end
end)
