-- Only appended for a requested frame. Read the final draw, without a second update.
camera()
for y=0,127 do
 local row="pixels "
 for x=0,127 do
  local c=pget(x,y)+1
  row..=sub("0123456789abcdef",c,c)
 end
 printh(row)
end
