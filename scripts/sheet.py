from PIL import Image;import glob,sys
f=[f'../p/{n}.png' for n in sys.argv[1].split(',')];s=Image.new('RGB',(1920,360*((len(f)+2)//3)))
for i,x in enumerate(f):
    try:s.paste(Image.open(x).convert('RGB').resize((640,360)),(i%3*640,i//3*360))
    except Exception as e:print(e)
s.save('../p/sheet.jpg')
