# Sumber dan lisensi suara

Suara meriam, ledakan, air, api, mesin, dan klakson di game ini dirakit dari rekaman yang sudah ada, bukan disintesis dari nol. Rekamannya dipotong, diubah lajunya, disaring, lalu ditumpuk oleh `tools/suara.py`.

Karena sebagian besar sumbernya berlisensi Creative Commons Attribution-ShareAlike 3.0, berkas hasilnya di `public/assets/suara` (kecuali `radio.mp3`) juga dibagikan dengan **[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)**. Lisensi ini berlaku untuk berkas suaranya, bukan untuk kode game. Kalau berkas suaranya disebar ulang, cantumkan daftar di bawah ini.

| Sumber | Dipakai untuk | Pembuat | Lisensi |
| --- | --- | --- | --- |
| [UFO: Alien Invasion](https://sourceforge.net/projects/ufoai/) | meriam, ledakan, peluncur, pecahan logam, api, petir, air, mesin diesel, bunyi menu | "Marine" Baklund, Gren, Christian Hoffmann, Slippycurb, alchemist_0 | CC BY-SA 3.0 |
| UFO: Alien Invasion, `breakwood02` sampai `04` | kayu patah | Independent.nu / Golgotha | domain publik |
| [OpenSFX](https://www.openttd.org) 1.0.3 | klakson kapal, mesin, uap, benturan, suara pesawat | OpenSFX Team dan perekam di bawah | CC BY-SA 3.0 (rekaman asalnya CC BY 3.0, CC0, dan sejenisnya) |
| [Unknown Horizons](https://unknown-horizons.org) | lonceng kapal, ombak, layar | Unknown Horizons Team | CC BY-SA 3.0 |
| [MegaGlest](https://github.com/MegaGlest/megaglest-data) | panah, bangunan runtuh, hujan | The Glest Team, The MegaGlest Team | CC BY-SA 3.0 |

Perekam yang tercantum di OpenSFX: Aldor, David R Barnes / earthcalling, 1sticky8, Bidone, Elaine Miller / Miselaineous, Matias.Reccius, Necrosensual, Q.K., sagetyrtle, saphix, simon.rue, SlykMrByches, Tom Haigh / audible-edge, Metzik, SpaceJoe, MrVasLuk, ibisradio, mcpable, ecfike, fkurz, JarredGibb, marvman, Jan Schupke alias Vehicle, Mark_Ian, Beviceps, ristooooo1, musicmasta1, AGFX, Anton, Benboncan, cfork, Derek Murphy / robbiesurp, www.digifishmusic.com / digifishmusic, dobroide, Goldy-sama, Halleck, han1, man, Marec, icmusic, jascha, JFBSAUVE, joedeshon, l0calh05t, Leady, Leon Milo / milo, lonemonk, NoiseCollector, patchen, Pooleside, Richard Frohlich / FreqMan, roscoetoon, Sedi, Stickinthemud, suonho, VEXST, bigpickle51, Cheeseheadburger, eliasheuninck, Bluesy1905, InspectorJ, swordofkings128, Lorenzo Sutton / lorenzosu.

## Suara awak kapal

`radio.mp3` dibuat `tools/radio.py` dengan model suara [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) dari OpenBMB (lisensi Apache-2.0, menurut kartu modelnya bebas dipakai komersial). Kapten dan petugas radionya adalah suara buatan yang dirancang dari uraian tertulis, tidak meniru orang sungguhan. Kejelasan tiap ucapan diperiksa dengan [whisper-small](https://huggingface.co/openai/whisper-small) dari OpenAI, yang tidak ikut di dalam game. Kalau nanti mau memakai rekaman pengisi suara sungguhan, cukup ganti `radio.mp3` dan `radio.json`.

## Musik

Digubah di `tools/musik.py` dan dibunyikan dengan soundfont FluidR3 GM (lisensi MIT) oleh Frank Wen.
