-- Goes through the rooms with everything in them at work, and logs for each picture the frames
-- since the last one, and how many frames had to wait for a picture.
--   MOLEY_HZ 60 for a display of 60 Hz
if STARTED then return end
STARTED = true
L = dofile(os.getenv("MOLEY_LIB"))
local PASSES, n, room, last, frames, late, worst, cool, from = 100, 0, -1, 0, 0, 0, 0, 0, nil
L.pass(function()
    if not from or room > 5 then return end
    if L.st("lives") ~= 5 then cool = 70 end                        -- a lost life stops the game
    L.st_put("lives", 5)
    local f, waited = L.frame, L.get("late")
    L.put("late", 0, 0)
    if cool > 0 then cool = cool - 1 elseif room >= 0 then
        n, frames, late, worst = n + 1, frames + f - last, late + waited, math.max(worst, f - last)
        if L.st("room") == 1 then L.st_put("reels_go", 50) end
        L.st_put("energy", (n * 16) % 128)                          -- the needle moves in each pass
        L.st_put("score", (n * 7) % 256)
    end
    last = f
    if room < 0 or n == PASSES then
        if room >= 0 then print(string.format("time room %d: %.3f frames for a pass, at most %d, %d frames waited", room, frames / n, worst, late)) end
        room, n, frames, late, worst, cool = room + 1, 0, 0, 0, 0, 70
        if room > 5 then L.stop() return end
        L.st_put("room", room) L.st_put("energy", 0x80)
    end
end)
L.each(function(f)
    if f == 300 and L.env("HZ") == 60 then
        L.io:write_u8(0x243B, 5) local v = L.io:read_u8(0x253B) L.io:write_u8(0x253B, v | 4)
    end
    if not from and f > 500 then L.key("space", f % 20 < 10) end
    if not from and L.st("lives") == 5 then from = f L.key("space", false) end
end)
