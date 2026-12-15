import sys,os,math
from PIL import Image,ImageDraw
def sheet(files,output,w=360,cols=4,rows=8):
 h=round(w*9/16)
 for i in range(0,len(files),cols*rows):
  paths=files[i:i+cols*rows];im=Image.new('RGB',(w*cols,(h+18)*math.ceil(len(paths)/cols)),(14,19,24));d=ImageDraw.Draw(im)
  for j,f in enumerate(paths):
   a=Image.open(f);a.thumbnail((w,h));x=j%cols*w;y=j//cols*(h+18);im.paste(a,(x,y));d.text((x+4,y+h+1),os.path.basename(f)[:-4])
  im.save(output+str(i//(cols*rows))+'.jpg',quality=92)
if __name__=='__main__':sheet(sys.argv[2:],sys.argv[1])
