"""Kota Hancur: jalan raya, apartemen jebol, gedung rangka, hanggar, jembatan putus, senja berasap."""
from arenakit import *
KAWAH.extend(KAWAH_BAKU); tanah(); dasar()
def blok(cx, cy, tipe, sd, fl):
    """fl = arah putar 180 untuk sisi lawan"""
    f = lambda a, b: (cx + fl * a, cy + fl * b)
    if tipe == 'apartemen':
        gedung(*f(-8, 8.5), 6, 7, 10, sd, .55, sd, balkon=True); gedung(*f(-7.5, -9.5), 7, 5, 7, sd + 1, .5, sd + 1); gedung(*f(8.5, -8.2), 5, 6, 12, sd + 2, .4, sd + 2); gedung(*f(9.5, 9.5), 5, 5, 5, sd + 3, .75, sd + 3); puing(*f(0, 0), 3.4, 1.4, 20, True); ASAP.append((*f(.6, .5), 4.5, 6.5))
    if tipe == 'rangka':
        rangka(*f(-4, 0), 22, 20, 3, 7.6, sd); gedung(*f(11.5, 8), 3, 6, 8, sd, .6, sd); puing(*f(11, -8), 4.6, 2.4, 34, True); ASAP.append((*f(-4, 1), 11.5, 8)); mobil(*f(-8, 5), .5, '5b3a30'); mobil(*f(2, -6), 2.2, bakar=True); petik(*f(-1, 6), .3)
    if tipe == 'plaza':
        gedung(*f(-10.5, 0), 4, 9, 6, sd, .8, sd); puing(*f(4, 7), 7, 3.6, 60, True); puing(*f(8, -9), 4.5, 2, 30); tabung('betonretak', (*f(3, -2), 0), 2.6, 1.0, 'cfcabf', 28); tabung('betonretak', (*f(3, -2), 1), 1.2, 5.5, 'd6d1c6', 18, .85); box('betonretak', (*f(4.2, -3), 1.5), (1.4, 1.6, 4), 'd6d1c6', M=acakM(.5)); ASAP.append((*f(4, 4), 4, 7.5)); gedung(*f(10.5, 1), 2, 4, 4, sd + 2, .6, sd + 5)
    if tipe == 'hanggar':
        hanggar(*f(0, -6), 26, 8, 0, sd, tinggi=1.1); gedung(*f(-7, 10), 8, 4, 6, sd, .5, sd); gedung(*f(9, 10.5), 5, 4, 9, sd + 1, .45, sd + 1); ASAP.append((*f(0, -6), 4, 7)); petik(*f(-6, -11), 0, 1.3, 4); drum(*f(5, -1.5), 4); truk(*f(7, -10), .2)
susun(blok, ('apartemen', 'rangka', 'hanggar', 'plaza')); tepi_gedung(); markas(); isi_jalur()
jembatan(-20, -15, 15, 11.5, 9, (-3, 5), tiang=(-11, 11)); jembatan(20, -15, 15, 11.5, 9, (-5, 3), tiang=(-11, 11))
ASAP.extend(ASAP_BAKU)
jauh(170, (7, 34), (.10, .078, .066), sun=(.35, -.55, .4))
selesai(((-.62, .45, .42), 4.2, (1, .66, .38)), .95, [((-88, -8, 9), (0, 4, 5)), ((-34, -20, 16), (-18, 26, 8)), ((-45, 6, 6), (-20, 0, 8)), ((-150, -110, 110), (0, 0, 0)), ((-75, -31, 5), (-45, -31, 5)), ((8, 40, 20), (-59, 25, 4))], dict(langit='kota'), .3)
