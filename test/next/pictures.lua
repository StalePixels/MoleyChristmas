-- Saves the RAM with all finished pictures, when a game has started. pictures.py reads it.
--   MOLEY_LOG
if STARTED then return end
STARTED = true
L = dofile(os.getenv("MOLEY_LIB"))
local from
L.each(function(f)
    if not from and f > 500 then L.key("space", f % 20 < 10) end
    if not from and L.st("lives") == 5 then from = f L.key("space", false) end
    if from and f == from + 60 then
        local o = assert(io.open(os.getenv("MOLEY_LOG"), "wb"))
        for p = 43, 95 do o:write(L.page(p, 0, 8192)) end
        for p = 32, 37 do o:write(L.page(p, 0, 8192)) end
        o:close()
        L.stop()
    end
end)
