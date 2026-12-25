"""Browser copies of the ground pictures. Alpha runs 255 (land) to 128 (water), so no colour is ever dropped or darkened by the browser"""
import sys; from PIL import Image
for n in ("Near","Far"):
    im=Image.open(sys.argv[1]+f"/T_CityGround{n}.png"); im.putalpha(im.getchannel("A").point(lambda a:255-a//2)); im.save(sys.argv[2]+f"/city_{n.lower()}.webp",quality=62,alpha_quality=80,method=4,exact=True)
