# -*- coding: utf-8 -*-
"""
FILM MOTION GRAFIS ISLAMI — "Lentera Sebelum Subuh"
================================================================
Gaya Film, format Reels 1080x1920 (9:16), karakter hero berjenggot
thobe Bright Blue, palet Vibrant Modern Psychology, matte tanpa glow,
cahaya putih dingin exposure 1.2, logo penutup lentera emas 2.5D
kanan bawah 3 detik. Naskah+VO disetujui Gar (14 Des 2026): 126 kata, VO 58,0 detik.
Durasi tiap segmen proporsional jumlah kata terhadap 58,0 detik,
30 fps, closing logo 3 detik.

Cara jalan:
  blender -b --python scene_film.py                # PREVIEW semua segmen
  MG_SEGMEN=3,7 blender -b --python scene_film.py  # preview segmen tertentu
  MG_MODE=FULL blender -b --python scene_film.py   # render full (setelah
                                                   # preview disetujui Gar)
"""

import bpy
import math
import os

FORMAT = os.environ.get("MG_FORMAT", "REELS")
MODE = os.environ.get("MG_MODE", "PREVIEW")
FPS = 30
DURASI_VO = 58.0  # detik, terukur dari vo.mp3

RESOLUSI = {"REELS": (1080, 1920), "YOUTUBE": (1920, 1080)}
assert FORMAT in RESOLUSI
RES_X, RES_Y = RESOLUSI[FORMAT]
VERTIKAL = FORMAT == "REELS"

PALET = {
    "slate":  "#202630",
    "putih":  "#F4F1E9",
    "biru":   "#579BCE",
    "emas":   "#FFC857",
    "ungu":   "#A78BFA",
}

BASE = os.path.dirname(os.path.abspath(__file__))
LOGO_PATH = os.path.join(BASE, "logo-penutup-lentera-emas-25d.png")

# ================= SEGMEN =================
# pose: (tangan_kiri, tangan_kanan, miring_kepala, condong_badan, z_grup)
# miring_kepala negatif = menunduk, positif = mendongak
SEGMEN = [
    dict(judul="Alarm Tiga Pagi", subtitle="Segala puji bagi Allah",
         latar="slate", aksen="emas", ilustrasi="alarm_pagi",
         pose=((-0.58, -0.58, 1.98), (0.58, -0.58, 1.98), -0.18, 0.08, -0.18),
         teks="Alarm berbunyi pukul tiga pagi. Seorang pria membuka mata, lalu berdoa: Alhamdulillahilladzi ahyana ba'da ma amatana wa ilaihin-nusyur. Segala puji bagi Allah yang menghidupkan kami setelah mematikan kami, dan kepada-Nya kami dibangkitkan."),
    dict(judul="Lentera Kecil", subtitle="Menyala, lalu berwudu",
         latar="slate", aksen="emas", ilustrasi="lentera_wudu",
         pose=((-0.42, -0.68, 1.12), (0.42, -0.68, 1.12), -0.30, 0.10, 0.0),
         teks="Ia menyalakan lentera kecil, mengambil wudu, lalu shalat tahajud dua rakaat."),
    dict(judul="Tahajud", subtitle="Shalat tahajudlah kamu",
         latar="slate", aksen="emas", ilustrasi="sajadah",
         pose=((-0.20, -0.52, 1.48), (0.20, -0.52, 1.48), -0.16, 0.03, 0.0),
         teks="Allah berfirman dalam surat Al-Isra ayat tujuh puluh sembilan: dan pada sebagian malam, shalat tahajudlah kamu sebagai ibadah tambahan bagimu."),
    dict(judul="Sujud Panjang", subtitle="Mohon ampun, ya Allah",
         latar="slate", aksen="emas", ilustrasi="sujud_cahaya", judul_z=4.15, sub_z=0.16,
         pose=((-0.58, -0.78, 0.38), (0.58, -0.78, 0.38), -0.42, 0.78, -0.12),
         teks="Dalam sujudnya yang panjang, ia berdoa memohon ampun dan pertolongan."),
    dict(judul="Azan Subuh", subtitle="Berangkat ke masjid, hati tenang",
         latar="ungu", aksen="emas", ilustrasi="masjid_fajar",
         pose=((-0.95, -0.20, 1.02), (1.00, -0.55, 1.32), 0.04, 0.08, 0.0),
         teks="Ketika azan Subuh berkumandang, ia berangkat ke masjid dengan hati yang tenang."),
    dict(judul="Cahaya di Hati", subtitle="Ilmu bermanfaat, rezeki baik, amal diterima",
         latar="biru", aksen="emas", ilustrasi="cahaya_hati", judul_z=4.15,
         pose=((-0.82, -0.52, 2.32), (0.82, -0.52, 2.32), 0.20, 0.03, 0.0),
         teks="Setelah shalat, ia berdoa: Allahumma inni as'aluka ilman nafi'an, wa rizqan thayyiban, wa amalan mutaqabbalan. Ya Allah, aku memohon ilmu yang bermanfaat, rezeki yang baik, dan amal yang diterima. Lentera kecil itu padam, tetapi cahaya di hatinya tetap menyala sepanjang hari."),
]


# ================= HELPER (basis paket render-motion-graphics) =================
def hex_ke_linear(hexstr):
    h = hexstr.lstrip("#")
    srgb = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
              for c in srgb]
    return (*linear, 1.0)


def material(nama, warna_hex, kasar=0.95):
    mat = bpy.data.materials.new(nama)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = hex_ke_linear(warna_hex)
    bsdf.inputs["Roughness"].default_value = kasar
    bsdf.inputs["Specular IOR Level"].default_value = 0.0
    return mat


MAT = {}


def mat(nama_warna):
    if nama_warna not in MAT:
        MAT[nama_warna] = material("mat_" + nama_warna, PALET[nama_warna])
    return MAT[nama_warna]


def bersih_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    for block in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras,
                  bpy.data.lights):
        for item in list(block):
            block.remove(item)


def pindah_ke(obj, koleksi):
    if obj.name not in koleksi.objects:
        koleksi.objects.link(obj)
    for kol in list(obj.users_collection):
        if kol != koleksi:
            kol.objects.unlink(obj)


def haluskan(obj, subdiv=0):
    if obj.type == "MESH":
        for poly in obj.data.polygons:
            poly.use_smooth = True
        if subdiv:
            mod = obj.modifiers.new("halus", "SUBSURF")
            mod.levels = 1
            mod.render_levels = subdiv
    return obj


def kubus(nama, lokasi, skala, warna, koleksi, rotasi=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=lokasi, rotation=rotasi)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = skala
    obj.data.materials.append(mat(warna))
    pindah_ke(obj, koleksi)
    return obj


def bola(nama, lokasi, radius, warna, koleksi, skala=(1, 1, 1), subdiv=0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=lokasi,
                                         segments=48, ring_count=32)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = skala
    obj.data.materials.append(mat(warna))
    haluskan(obj, subdiv)
    pindah_ke(obj, koleksi)
    return obj


def silinder(nama, lokasi, radius, tinggi, warna, koleksi, rotasi=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=tinggi,
                                        vertices=48,
                                        location=lokasi, rotation=rotasi)
    obj = bpy.context.active_object
    obj.name = nama
    obj.data.materials.append(mat(warna))
    haluskan(obj)
    pindah_ke(obj, koleksi)
    return obj


def kerucut(nama, lokasi, r1, r2, tinggi, warna, koleksi, rotasi=(0, 0, 0),
            skala=(1, 1, 1)):
    bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=r2, depth=tinggi,
                                    vertices=48, location=lokasi,
                                    rotation=rotasi)
    obj = bpy.context.active_object
    obj.name = nama
    obj.scale = skala
    obj.data.materials.append(mat(warna))
    haluskan(obj, subdiv=1)
    pindah_ke(obj, koleksi)
    return obj


def torus(nama, lokasi, radius_besar, radius_kecil, warna, koleksi,
          rotasi=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=radius_besar,
                                     minor_radius=radius_kecil,
                                     major_segments=72, minor_segments=24,
                                     location=lokasi, rotation=rotasi)
    obj = bpy.context.active_object
    obj.name = nama
    obj.data.materials.append(mat(warna))
    haluskan(obj, subdiv=1)
    pindah_ke(obj, koleksi)
    return obj


def teks(nama, isi, lokasi, ukuran, warna, koleksi, rata="CENTER", lebar=0):
    curve = bpy.data.curves.new(nama, type="FONT")
    curve.body = isi
    curve.size = ukuran
    curve.align_x = rata
    curve.align_y = "CENTER"
    if lebar:
        curve.text_boxes[0].width = lebar
    curve.extrude = 0.02
    obj = bpy.data.objects.new(nama, curve)
    obj.location = (lokasi[0] - lebar / 2, lokasi[1], lokasi[2]) if lebar \
        else lokasi
    obj.rotation_euler = (math.radians(90), 0, 0)
    curve.materials.append(mat(warna))
    obj.visible_shadow = False
    koleksi.objects.link(obj)
    return obj


def lengan(nama, bahu, tangan, warna, koleksi):
    from mathutils import Vector
    b, t = Vector(bahu), Vector(tangan)
    arah = b - t
    panjang = arah.length
    bpy.ops.mesh.primitive_cone_add(radius1=0.125, radius2=0.20,
                                    depth=panjang, vertices=48,
                                    location=(b + t) / 2)
    obj = bpy.context.active_object
    obj.name = nama
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(
        arah.normalized())
    obj.data.materials.append(mat(warna))
    haluskan(obj, subdiv=2)
    pindah_ke(obj, koleksi)
    tangan_obj = bola(nama + "_tangan", tuple(t), 0.145, "putih", koleksi,
                      subdiv=1)
    return [obj, tangan_obj]


def buat_karakter(koleksi, pose):
    """Karakter hero Gar dengan pose per segmen.
    pose = (tangan_kiri, tangan_kanan, miring_kepala, condong_badan, z_grup)"""
    tangan_kiri, tangan_kanan, miring_kepala, condong, z_grup = pose
    grup = bpy.data.objects.new("Karakter", None)
    koleksi.objects.link(grup)
    grup.location = (0, 0, 0)
    grup.rotation_euler = (0, 0, 0)
    bagian = []
    bagian.append(bola("thobe", (0, 0, 0.92), 1.0, "biru", koleksi,
                       skala=(0.86, 0.70, 0.98), subdiv=2))
    kerah = torus("kerah", (0, -0.05, 1.80), 0.33, 0.07, "emas", koleksi)
    kerah.scale = (1, 0.85, 1)
    bagian.append(kerah)
    # grup kepala agar bisa menunduk/mendongak
    kepala_grup = bpy.data.objects.new("KepalaGrup", None)
    koleksi.objects.link(kepala_grup)
    kepala_grup.location = (0, 0, 1.95)
    kepala_grup.rotation_euler = (miring_kepala, 0, 0)
    kepala_bagian = [
        bola("kepala", (0, 0, 2.18), 0.52, "putih", koleksi, subdiv=1),
        bola("jenggot", (0, -0.28, 1.90), 0.42, "slate", koleksi,
             skala=(0.95, 0.78, 1.08), subdiv=1),
        bola("mata_kiri", (-0.18, -0.47, 2.30), 0.055, "slate", koleksi),
        bola("mata_kanan", (0.18, -0.47, 2.30), 0.055, "slate", koleksi),
    ]
    for obj in kepala_bagian:
        pindah_ke(obj, koleksi)
        obj.parent = kepala_grup
        # pertahankan posisi dunia saat parenting
        obj.matrix_parent_inverse = kepala_grup.matrix_world.inverted()
    bagian.append(kepala_grup)
    bagian += lengan("lengan_kiri", (-0.60, -0.05, 1.58), tangan_kiri,
                     "biru", koleksi)
    bagian += lengan("lengan_kanan", (0.60, -0.05, 1.58), tangan_kanan,
                     "biru", koleksi)
    for obj in bagian:
        pindah_ke(obj, koleksi)
        if obj.parent is None:
            obj.parent = grup
            obj.matrix_parent_inverse = grup.matrix_world.inverted()
    grup.location = (0, 0, z_grup)
    grup.rotation_euler = (condong, 0, 0)
    return grup


def bar_bulat(nama, lokasi, lebar_total, radius, warna, koleksi):
    x, y, z = lokasi
    panjang = lebar_total - 2 * radius
    bagian = [silinder(nama, lokasi, radius, panjang, warna, koleksi,
                       rotasi=(0, math.radians(90), 0))]
    for sisi in (-1, 1):
        bagian.append(bola(f"{nama}_ujung{sisi}",
                           (x + sisi * panjang / 2, y, z), radius, warna,
                           koleksi, subdiv=1))
    for obj in bagian:
        obj.scale.y = 0.18
        obj.visible_shadow = False
    return bagian


def bidang_gambar(nama, path, lokasi, lebar, koleksi):
    """PNG transparan sebagai bidang emisi (logo / teks Arab)."""
    gambar = bpy.data.images.load(path)
    aspek = gambar.size[1] / gambar.size[0]
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=lokasi)
    obj = bpy.context.active_object
    obj.name = nama
    obj.rotation_euler = (math.radians(90), 0, 0)
    obj.scale = (lebar, lebar * aspek, 1)
    m = bpy.data.materials.new("mat_" + nama)
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    emit = nodes.new("ShaderNodeEmission")
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = gambar
    emit.inputs["Strength"].default_value = 1.0
    mix = nodes.new("ShaderNodeMixShader")
    transp = nodes.new("ShaderNodeBsdfTransparent")
    links.new(tex.outputs["Color"], emit.inputs["Color"])
    links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    links.new(transp.outputs[0], mix.inputs[1])
    links.new(emit.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], out.inputs["Surface"])
    obj.data.materials.append(m)
    obj.visible_shadow = False
    pindah_ke(obj, koleksi)
    return obj


def bulan_sabit(nama, lokasi, radius, warna, warna_tutup, koleksi):
    x, y, z = lokasi
    bagian = [bola(nama, lokasi, radius, warna, koleksi,
                   skala=(1, 0.22, 1), subdiv=1)]
    tutup = bola(nama + "_tutup", (x + radius * 0.42, y - 0.06, z + radius * 0.18),
                 radius * 0.88, warna_tutup, koleksi,
                 skala=(1, 0.22, 1), subdiv=1)
    bagian.append(tutup)
    for obj in bagian:
        obj.visible_shadow = False
    return bagian


def lentera(nama, lokasi, koleksi, skala=1.0):
    x, y, z = lokasi
    s = skala
    bagian = [
        torus(nama + "_gantungan", (x, y, z + 0.52 * s), 0.11 * s, 0.03 * s,
              "emas", koleksi, rotasi=(math.radians(90), 0, 0)),
        kerucut(nama + "_atap", (x, y, z + 0.34 * s), 0.30 * s, 0.10 * s,
                0.22 * s, "emas", koleksi),
        silinder(nama + "_kaca", (x, y, z), 0.24 * s, 0.52 * s, "putih",
                 koleksi),
        bola(nama + "_api", (x, y - 0.05, z - 0.02 * s), 0.13 * s, "emas",
             koleksi, skala=(1, 0.8, 1.5), subdiv=1),
        kerucut(nama + "_alas", (x, y, z - 0.36 * s), 0.10 * s, 0.26 * s,
                0.20 * s, "emas", koleksi),
    ]
    for obj in bagian:
        obj.visible_shadow = False
    return bagian


def awan(nama, lokasi, koleksi, warna="putih"):
    x, y, z = lokasi
    bagian = [
        bola(nama, lokasi, 0.48, warna, koleksi, skala=(1.5, 0.35, 0.55),
             subdiv=1),
        bola(nama + "_kecil", (x - 0.5, y, z + 0.2), 0.33, warna, koleksi,
             skala=(1.3, 0.35, 0.6), subdiv=1),
    ]
    for obj in bagian:
        obj.visible_shadow = False
    return bagian


def burung(nama, lokasi, koleksi, warna="putih", skala=1.0):
    x, y, z = lokasi
    s = skala
    bagian = [bola(nama + "_badan", lokasi, 0.16 * s, warna, koleksi,
                   skala=(1.5, 0.5, 0.7), subdiv=1)]
    for sisi in (-1, 1):
        sayap = kerucut(f"{nama}_sayap{sisi}",
                        (x + sisi * 0.30 * s, y, z + 0.10 * s),
                        0.13 * s, 0.01, 0.55 * s, warna, koleksi,
                        rotasi=(0, sisi * math.radians(62), 0),
                        skala=(1, 0.35, 1))
        bagian.append(sayap)
    for obj in bagian:
        obj.visible_shadow = False
    return bagian


def lingkungan_dasar(koleksi, latar, aksen, awalan, arch=False, pilar=False,
                     awan_ada=False, karpet=True):
    """Dinding jauh + lantai disc + karpet disc; arch/pilar/awan opsional."""
    kubus(f"dinding_{awalan}", (0, 3.4, 2.0), (14, 0.15, 9), latar, koleksi)
    silinder(f"lantai_{awalan}", (0, 0.5, -0.04), 8.0, 0.08, "slate",
             koleksi)
    if karpet:
        silinder(f"karpet_{awalan}", (0, -0.15, 0.035), 1.55, 0.07, aksen,
                 koleksi)
        silinder(f"karpet_dalam_{awalan}", (0, -0.15, 0.055), 1.15, 0.07,
                 "slate" if aksen != "slate" else "putih", koleksi)
    if arch:
        a = torus(f"arch_{awalan}", (0, 1.5, 2.0), 2.12, 0.15, aksen,
                  koleksi, rotasi=(math.radians(90), 0, 0))
        a.visible_shadow = False
    if pilar:
        warna_pilar = "putih" if latar != "putih" else "slate"
        for sisi in (-1, 1):
            px = sisi * 2.55
            silinder(f"pilar_{awalan}_{sisi}", (px, 1.2, 1.8), 0.22, 3.6,
                     warna_pilar, koleksi)
            bola(f"pilar_kepala_{awalan}_{sisi}", (px, 1.2, 3.78), 0.34,
                 aksen, koleksi, subdiv=1)
            bola(f"pilar_alas_{awalan}_{sisi}", (px, 1.2, 0.14), 0.36,
                 warna_pilar, koleksi, skala=(1, 1, 0.45), subdiv=1)
    if awan_ada:
        for sisi in (-1, 1):
            awan(f"awan_{awalan}_{sisi}", (sisi * 2.35, 1.4, 5.55), koleksi)


# ================= ILUSTRASI PER SEGMEN =================
def il_kamar_malam(kol, aksen):
    bagian = []
    # jendela lengkung kiri + bulan sabit di dalamnya
    j = torus("jendela", (-2.0, 2.6, 3.35), 0.85, 0.09, "putih", kol,
              rotasi=(math.radians(90), 0, 0))
    j.visible_shadow = False
    bagian.append(j)
    bagian.append(silinder("jendela_tiang", (-2.0, 2.6, 3.35), 0.045, 1.7,
                           "putih", kol))
    bagian += bulan_sabit("bulan_jendela", (-2.0, 2.55, 3.55), 0.36,
                          "emas", "slate", kol)
    bagian += lentera("lentera_kamar", (2.05, 0.9, 2.55), kol, skala=1.15)
    for i, (x, z) in enumerate([(-1.1, 5.2), (0.6, 5.5), (2.4, 4.6),
                                (-2.7, 4.9)]):
        b = bola(f"bintang_{i}", (x, 2.7, z), 0.07, "putih", kol, subdiv=1)
        b.visible_shadow = False
        bagian.append(b)
    return bagian


def il_laut_dalam(kol, aksen):
    bagian = []
    # ikan besar siluet slate di belakang kanan atas
    ikan = bola("ikan", (1.45, 2.2, 3.75), 0.78, "slate", kol,
                skala=(1.55, 0.45, 0.62), subdiv=1)
    ekor = kerucut("ikan_ekor", (2.85, 2.2, 3.75), 0.52, 0.02, 0.85,
                   "slate", kol, rotasi=(0, math.radians(-90), 0),
                   skala=(1, 0.28, 1))
    mata = bola("ikan_mata", (0.62, 1.82, 3.95), 0.09, "putih", kol)
    for obj in (ikan, ekor, mata):
        obj.visible_shadow = False
        bagian.append(obj)
    # gelombang bola pipih berlapis
    for baris, (z, y, warna) in enumerate([(0.55, 2.0, "ungu"),
                                           (1.05, 2.5, "putih"),
                                           (4.95, 2.6, "ungu")]):
        for i in range(5):
            x = -2.8 + i * 1.4 + (0.7 if baris % 2 else 0)
            g = bola(f"gelombang_{baris}_{i}", (x, y, z), 0.55, warna, kol,
                     skala=(1.5, 0.30, 0.42), subdiv=1)
            g.visible_shadow = False
            bagian.append(g)
    # gelembung
    for i, (x, z, r) in enumerate([(-2.2, 2.6, 0.13), (-1.7, 3.3, 0.09),
                                   (2.5, 2.4, 0.11), (-2.6, 4.2, 0.08),
                                   (0.9, 5.0, 0.10)]):
        g = bola(f"gelembung_{i}", (x, 1.9, z), r, "putih", kol, subdiv=1)
        g.visible_shadow = False
        bagian.append(g)
    return bagian


def il_doa_arab(kol, aksen):
    bagian = [bidang_gambar("teks_doa_arab", DOA_PATH, (0, 1.1, 4.05), 4.7,
                            kol)]
    for i, (x, z) in enumerate([(-2.5, 3.0), (2.5, 3.0), (-2.7, 5.3),
                                (2.7, 5.3)]):
        b = bola(f"bintang_doa_{i}", (x, 2.4, z), 0.09, "emas", kol,
                 subdiv=1)
        b.visible_shadow = False
        bagian.append(b)
    return bagian


def il_cahaya_emas(kol, aksen):
    bagian = []
    matahari = bola("cahaya_besar", (0, 2.7, 5.82), 0.70, "emas", kol,
                    skala=(1, 0.25, 1), subdiv=1)
    matahari.visible_shadow = False
    bagian.append(matahari)
    ring = torus("cahaya_ring", (0, 2.7, 5.82), 0.96, 0.06, "emas", kol,
                 rotasi=(math.radians(90), 0, 0))
    ring.visible_shadow = False
    bagian.append(ring)
    for i, (x, z, r) in enumerate([(-1.6, 4.2, 0.13), (1.7, 4.4, 0.11),
                                   (-2.2, 3.4, 0.09), (2.3, 3.2, 0.14),
                                   (-0.9, 3.6, 0.08), (1.0, 3.7, 0.08)]):
        b = bola(f"percik_emas_{i}", (x, 2.2, z), r, "emas", kol, subdiv=1)
        b.visible_shadow = False
        bagian.append(b)
    return bagian


def il_kitab(kol, aksen):
    bagian = []
    # sampul + dua halaman terbuka di depan karakter
    sampul = kubus("kitab_sampul", (0, -1.45, 0.82), (1.52, 0.88, 0.07),
                   "biru", kol, rotasi=(math.radians(-34), 0, 0))
    bagian.append(sampul)
    for sisi in (-1, 1):
        halaman = kubus(f"kitab_halaman{sisi}",
                        (sisi * 0.72, -1.50, 0.92), (0.70, 0.78, 0.045),
                        "putih", kol,
                        rotasi=(math.radians(-34), sisi * math.radians(7), 0))
        bagian.append(halaman)
        for i in range(3):
            garis = kubus(f"kitab_garis{sisi}_{i}",
                          (sisi * 0.72, -1.78 + i * 0.10, 1.18 - i * 0.20),
                          (0.48, 0.02, 0.028), "slate", kol,
                          rotasi=(math.radians(-34),
                                  sisi * math.radians(7), 0))
            garis.visible_shadow = False
            bagian.append(garis)
    cahaya = bola("kitab_cahaya", (0, -1.35, 1.62), 0.13, "emas", kol,
                  subdiv=1)
    cahaya.visible_shadow = False
    bagian.append(cahaya)
    return bagian


def il_fajar_tasbih(kol, aksen):
    bagian = []
    matahari = bola("matahari_fajar", (-2.15, 2.8, 1.25), 0.58, "emas", kol,
                    skala=(1, 0.25, 1), subdiv=1)
    matahari.visible_shadow = False
    bagian.append(matahari)
    bagian += awan("awan_fajar", (2.3, 2.2, 4.9), kol)
    # tasbih melingkar di depan karakter
    for i in range(12):
        a = 2 * math.pi * i / 12
        b = bola(f"tasbih_{i}",
                 (1.22 + 0.46 * math.cos(a), -0.95, 1.12 + 0.46 * math.sin(a)),
                 0.075, "ungu" if i % 2 else "emas", kol, subdiv=1)
        b.visible_shadow = False
        bagian.append(b)
    return bagian


def il_sajadah(kol, aksen):
    bagian = []
    sajadah = kubus("sajadah", (0, -0.75, 0.06), (0.88, 1.55, 0.035),
                    "ungu", kol)
    bagian.append(sajadah)
    lengkung = torus("sajadah_lengkung", (0, -1.95, 0.10), 0.42, 0.045,
                     "emas", kol)
    lengkung.scale = (1, 1.35, 0.35)
    lengkung.visible_shadow = False
    bagian.append(lengkung)
    bagian += lentera("lentera_shalat", (2.1, 0.7, 1.55), kol, skala=1.25)
    bagian += bulan_sabit("bulan_besar", (-2.15, 2.6, 4.35), 0.52,
                          "emas", "slate", kol)
    return bagian


def il_arch_awan(kol, aksen):
    # arch + pilar + awan digambar lingkungan_dasar via flag; di sini kosong
    return []


def il_tasbih_hati(kol, aksen):
    bagian = []
    # tasbih melingkar besar di belakang karakter
    for i in range(18):
        a = 2 * math.pi * i / 18
        b = bola(f"tasbih_besar_{i}",
                 (1.68 * math.cos(a), 1.75, 2.25 + 1.68 * math.sin(a)),
                 0.115, "emas" if i % 2 else "ungu", kol, subdiv=1)
        b.visible_shadow = False
        bagian.append(b)
    # hati emas melayang kanan atas
    hx, hy, hz = 1.95, 0.8, 3.65
    for sisi in (-1, 1):
        h = bola(f"hati_bulat{sisi}", (hx + sisi * 0.20, hy, hz + 0.16),
                 0.24, "emas", kol, skala=(1, 0.55, 1), subdiv=1)
        h.visible_shadow = False
        bagian.append(h)
    ujung = kerucut("hati_ujung", (hx, hy, hz - 0.18), 0.34, 0.02, 0.62,
                    "emas", kol, rotasi=(math.radians(180), 0, 0),
                    skala=(1, 0.55, 1))
    ujung.visible_shadow = False
    bagian.append(ujung)
    return bagian


def il_jalan_pagi(kol, aksen):
    bagian = []
    jalan = kubus("jalan_setapak", (0, 0.95, 0.045), (0.85, 2.7, 0.03),
                  "putih", kol)
    bagian.append(jalan)
    for sisi in (-1, 1):
        px = sisi * 2.35
        bagian.append(silinder(f"pohon_batang{sisi}", (px, 1.7, 0.85), 0.14,
                               1.7, "slate", kol))
        tajuk = bola(f"pohon_tajuk{sisi}", (px, 1.7, 2.25), 0.72,
                     "ungu" if sisi < 0 else "biru", kol, subdiv=1)
        tajuk.visible_shadow = False
        bagian.append(tajuk)
        tajuk2 = bola(f"pohon_tajuk2{sisi}", (px - sisi * 0.45, 1.7, 2.75),
                      0.48, "biru" if sisi < 0 else "ungu", kol, subdiv=1)
        tajuk2.visible_shadow = False
        bagian.append(tajuk2)
    matahari = bola("matahari_pagi", (2.25, 2.7, 4.75), 0.52, "emas", kol,
                    skala=(1, 0.25, 1), subdiv=1)
    matahari.visible_shadow = False
    bagian.append(matahari)
    return bagian


def il_langit_burung(kol, aksen):
    bagian = []
    matahari = bola("matahari_besar", (2.05, 2.7, 4.65), 0.72, "emas", kol,
                    skala=(1, 0.25, 1), subdiv=1)
    matahari.visible_shadow = False
    bagian.append(matahari)
    bagian += burung("burung_1", (-1.9, 1.6, 4.55), kol, skala=1.1)
    bagian += burung("burung_2", (-0.9, 1.9, 5.05), kol, skala=0.85)
    bagian += burung("burung_3", (0.55, 2.1, 4.35), kol, skala=0.7)
    bagian += awan("awan_langit_kiri", (-2.35, 1.6, 3.55), kol)
    bagian += awan("awan_langit_kanan", (2.45, 1.8, 3.15), kol)
    return bagian


def il_kelopak_emas(kol, aksen):
    bagian = []
    matahari = bola("matahari_syukur", (0, 2.9, 5.62), 0.68, "emas", kol,
                    skala=(1, 0.25, 1), subdiv=1)
    matahari.visible_shadow = False
    bagian.append(matahari)
    posisi = [(-2.2, 3.9), (-1.5, 3.1), (-2.6, 2.4), (-1.1, 4.4),
              (2.2, 3.8), (1.6, 3.0), (2.6, 2.5), (1.2, 4.5),
              (-1.9, 1.7), (2.0, 1.8), (-0.7, 3.5), (0.8, 3.4)]
    for i, (x, z) in enumerate(posisi):
        k = bola(f"kelopak_{i}", (x, 1.3, z), 0.13,
                 "emas" if i % 3 else "ungu", kol,
                 skala=(1.4, 0.35, 0.7), subdiv=1)
        k.rotation_euler = (0, 0, math.radians(25 * (i % 5 - 2)))
        k.visible_shadow = False
        bagian.append(k)
    return bagian


def il_pintu_cahaya(kol, aksen):
    bagian = []
    # bidang cahaya putih di dalam arch emas besar
    cahaya = kubus("pintu_cahaya_bidang", (0, 2.25, 2.05), (1.52, 0.08, 1.95),
                   "putih", kol)
    cahaya.visible_shadow = False
    bagian.append(cahaya)
    arch = torus("pintu_arch", (0, 1.95, 2.05), 1.95, 0.17, "emas", kol,
                 rotasi=(math.radians(90), 0, 0))
    arch.visible_shadow = False
    bagian.append(arch)
    for sisi in (-1, 1):
        bagian.append(silinder(f"pintu_pilar{sisi}", (sisi * 1.95, 1.95, 1.05),
                               0.17, 2.1, "putih", kol))
        bola_p = bola(f"pintu_pilar_kepala{sisi}", (sisi * 1.95, 1.95, 2.28),
                      0.26, "emas", kol, subdiv=1)
        bola_p.visible_shadow = False
        bagian.append(bola_p)
    return bagian


def il_pagi_penuh(kol, aksen):
    bagian = []
    matahari = bola("matahari_penuh", (0, 2.9, 5.95), 0.62, "emas", kol,
                    skala=(1, 0.25, 1), subdiv=1)
    matahari.visible_shadow = False
    bagian.append(matahari)
    ring = torus("matahari_ring", (0, 2.9, 5.95), 0.86, 0.06, "emas", kol,
                 rotasi=(math.radians(90), 0, 0))
    ring.visible_shadow = False
    bagian.append(ring)
    bagian += burung("burung_pagi_1", (-2.0, 1.7, 4.3), kol, skala=1.0)
    bagian += burung("burung_pagi_2", (2.1, 1.9, 3.8), kol, skala=0.8)
    bagian += awan("awan_pagi_kiri", (-2.4, 1.6, 3.3), kol)
    bagian += awan("awan_pagi_kanan", (2.45, 1.8, 5.35), kol)
    return bagian



def il_alarm_pagi(kol, aksen):
    bagian = []
    # jam dinding besar kiri atas: ring emas, muka putih, jarum pukul 3
    cx, cy, cz = -1.95, 2.35, 3.95
    ring = torus("jam_ring", (cx, cy, cz), 0.78, 0.10, "emas", kol,
                 rotasi=(math.radians(90), 0, 0))
    muka = bola("jam_muka", (cx, cy + 0.04, cz), 0.74, "putih", kol,
                skala=(1, 0.16, 1), subdiv=1)
    bagian += [ring, muka]
    # jarum jam ke kanan (angka 3), jarum menit ke atas
    bagian.append(kubus("jam_jarum_jam", (cx + 0.24, cy - 0.10, cz),
                        (0.24, 0.035, 0.055), "slate", kol))
    bagian.append(kubus("jam_jarum_menit", (cx, cy - 0.10, cz + 0.30),
                        (0.045, 0.035, 0.30), "slate", kol))
    bagian.append(bola("jam_poros", (cx, cy - 0.14, cz), 0.09, "emas", kol, subdiv=1))
    for i in range(12):
        a = 2 * math.pi * i / 12
        bagian.append(bola(f"jam_titik_{i}",
                           (cx + 0.60 * math.cos(a), cy - 0.09, cz + 0.60 * math.sin(a)),
                           0.035, "slate", kol, subdiv=1))
    # bel alarm kecil di atas jam
    for sisi in (-1, 1):
        bagian.append(bola(f"jam_bel{sisi}", (cx + sisi * 0.55, cy, cz + 0.82),
                           0.20, "emas", kol, skala=(1, 0.45, 0.72), subdiv=1))
    # jendela lengkung kanan + bulan sabit + bintang
    j = torus("jendela_subuh", (2.05, 2.6, 3.75), 0.78, 0.085, "putih", kol,
              rotasi=(math.radians(90), 0, 0))
    bagian.append(j)
    bagian.append(silinder("jendela_subuh_tiang", (2.05, 2.6, 3.75), 0.04, 1.56, "putih", kol))
    bagian += bulan_sabit("bulan_jendela_subuh", (2.05, 2.55, 3.95), 0.34, "emas", "slate", kol)
    for i, (x, z) in enumerate([(-0.7, 5.35), (0.75, 5.55), (2.75, 5.0), (-2.8, 5.15)]):
        bagian.append(bola(f"bintang_alarm_{i}", (x, 2.7, z), 0.07, "putih", kol, subdiv=1))
    for obj in bagian:
        obj.visible_shadow = False
    return bagian


def il_lentera_wudu(kol, aksen):
    bagian = []
    bagian += lentera("lentera_besar", (1.95, 0.55, 1.95), kol, skala=1.9)
    # baskom wudu di depan kiri + tetes air biru melayang
    bagian.append(silinder("baskom_wudu", (-1.38, -0.85, 0.72), 0.62, 0.34, "biru", kol))
    bagian.append(silinder("air_wudu", (-1.38, -0.85, 0.90), 0.52, 0.06, "putih", kol))
    tetes = [(-1.95, 1.35, 0.13), (-1.45, 1.72, 0.16), (-0.95, 1.38, 0.12),
             (-1.70, 2.15, 0.10), (-1.15, 2.28, 0.09), (-2.25, 2.45, 0.08)]
    for i, (x, z, r) in enumerate(tetes):
        d = bola(f"tetes_wudu_{i}", (x, -0.55, z), r, "biru", kol,
                 skala=(0.78, 0.55, 1.35), subdiv=1)
        d.visible_shadow = False
        bagian.append(d)
    bagian += bulan_sabit("bulan_wudu", (-2.25, 2.6, 4.55), 0.42, "emas", "slate", kol)
    for i, (x, z) in enumerate([(0.5, 5.35), (2.55, 4.9), (-0.8, 4.85)]):
        b = bola(f"bintang_wudu_{i}", (x, 2.7, z), 0.07, "putih", kol, subdiv=1)
        b.visible_shadow = False
        bagian.append(b)
    return bagian


def il_sujud_cahaya(kol, aksen):
    bagian = []
    sajadah = kubus("sajadah_sujud", (0, -0.72, 0.06), (0.92, 1.62, 0.035), "ungu", kol)
    bagian.append(sajadah)
    lengkung = torus("sajadah_sujud_lengkung", (0, -1.98, 0.10), 0.44, 0.045, "emas", kol)
    lengkung.scale = (1, 1.35, 0.35)
    lengkung.visible_shadow = False
    bagian.append(lengkung)
    bagian += lentera("lentera_sujud", (2.05, 0.65, 1.35), kol, skala=1.2)
    # cahaya emas lembut dari atas (bola + ring, matte)
    cahaya = bola("cahaya_sujud", (0, 2.55, 5.55), 0.62, "emas", kol,
                  skala=(1, 0.25, 1), subdiv=1)
    ring = torus("cahaya_sujud_ring", (0, 2.55, 5.55), 0.86, 0.055, "emas", kol,
                 rotasi=(math.radians(90), 0, 0))
    bagian += [cahaya, ring]
    for i, (x, z, r) in enumerate([(-1.5, 4.25, 0.11), (1.55, 4.35, 0.10),
                                   (-2.15, 3.45, 0.08), (2.25, 3.35, 0.12),
                                   (-0.8, 3.65, 0.07), (0.85, 3.75, 0.07)]):
        b = bola(f"percik_sujud_{i}", (x, 2.1, z), r, "emas", kol, subdiv=1)
        b.visible_shadow = False
        bagian.append(b)
    for obj in bagian:
        obj.visible_shadow = False
    return bagian


def il_masjid_fajar(kol, aksen):
    bagian = []
    # matahari fajar besar di horizon belakang karakter
    matahari = bola("matahari_fajar_masjid", (-1.65, 3.0, 2.05), 0.92, "emas", kol,
                    skala=(1, 0.18, 1), subdiv=1)
    bagian.append(matahari)
    # pita horizon ungu/biru
    for i, (z, warna) in enumerate([(0.52, "biru"), (0.78, "putih")]):
        pita = bola(f"horizon_fajar_{i}", (0, 2.85, z), 0.62, warna, kol,
                    skala=(5.2, 0.22, 0.34), subdiv=1)
        bagian.append(pita)
    # siluet masjid slate: kubah tengah belakang + dua menara
    kubah = bola("masjid_kubah", (0, 2.55, 3.05), 0.82, "slate", kol,
                 skala=(1.12, 0.38, 0.88), subdiv=1)
    badan = kubus("masjid_badan", (0, 2.55, 1.55), (1.18, 0.28, 0.95), "slate", kol)
    bagian += [kubah, badan]
    bagian.append(silinder("masjid_finial", (0, 2.55, 3.92), 0.045, 0.42, "emas", kol))
    bagian += bulan_sabit("masjid_bulan", (0.08, 2.5, 4.28), 0.24, "emas", "ungu", kol)
    for sisi in (-1, 1):
        mx = sisi * 2.28
        bagian.append(silinder(f"menara_{sisi}", (mx, 2.35, 1.85), 0.24, 3.7, "slate", kol))
        bagian.append(silinder(f"menara_balkon_{sisi}", (mx, 2.35, 3.05), 0.38, 0.20, "emas", kol))
        bagian.append(kerucut(f"menara_atap_{sisi}", (mx, 2.35, 4.05), 0.42, 0.03, 0.95, "slate", kol))
        bagian.append(bola(f"menara_bola_{sisi}", (mx, 2.35, 4.62), 0.10, "emas", kol, subdiv=1))
    # jalan menuju masjid
    bagian.append(kubus("jalan_masjid", (0, 0.95, 0.045), (0.82, 2.75, 0.03), "putih", kol))
    bagian += burung("burung_fajar_1", (-2.15, 1.8, 4.25), kol, skala=0.9)
    bagian += burung("burung_fajar_2", (2.05, 2.0, 4.55), kol, skala=0.72)
    for obj in bagian:
        obj.visible_shadow = False
    return bagian


def il_cahaya_hati(kol, aksen):
    bagian = il_pagi_penuh(kol, aksen)
    # lentera kecil padam di samping (slate/putih, tanpa api emas besar)
    bagian += lentera("lentera_padum", (2.05, 0.45, 0.95), kol, skala=0.82)
    # hati emas kecil melayang kiri atas
    hx, hy, hz = -1.95, 0.85, 3.75
    for sisi in (-1, 1):
        h = bola(f"hati_subuh_bulat{sisi}", (hx + sisi * 0.18, hy, hz + 0.15),
                 0.22, "emas", kol, skala=(1, 0.55, 1), subdiv=1)
        h.visible_shadow = False
        bagian.append(h)
    ujung = kerucut("hati_subuh_ujung", (hx, hy, hz - 0.17), 0.31, 0.02, 0.56,
                    "emas", kol, rotasi=(math.radians(180), 0, 0), skala=(1, 0.55, 1))
    ujung.visible_shadow = False
    bagian.append(ujung)
    return bagian


ILUSTRASI = {
    "alarm_pagi": il_alarm_pagi,
    "lentera_wudu": il_lentera_wudu,
    "sajadah": il_sajadah,
    "sujud_cahaya": il_sujud_cahaya,
    "masjid_fajar": il_masjid_fajar,
    "cahaya_hati": il_cahaya_hati,
}
FLAG_LINGKUNGAN = {
    "masjid_fajar": dict(karpet=False),
}


def hitung_jadwal():
    """Durasi segmen proporsional kata terhadap DURASI_VO."""
    kata = [len(s["teks"].split()) for s in SEGMEN]
    total_kata = sum(kata)
    total_frame_vo = round(DURASI_VO * FPS)
    jadwal, frame = [], 1
    for i, k in enumerate(kata):
        if i == len(kata) - 1:
            durasi_frame = total_frame_vo - (frame - 1)
        else:
            durasi_frame = round(k / total_kata * total_frame_vo)
        jadwal.append((frame, frame + durasi_frame - 1, durasi_frame / FPS, k))
        frame += durasi_frame
    return jadwal, total_kata


def main():
    bersih_scene()
    scene = bpy.context.scene

    scene.render.engine = "CYCLES"
    scene.cycles.samples = int(os.environ.get(
        "MG_SAMPLES", 16 if MODE == "PREVIEW" else 32))
    scene.cycles.use_denoising = True
    scene.cycles.device = "CPU"
    scene.render.resolution_x = RES_X
    scene.render.resolution_y = RES_Y
    scene.render.resolution_percentage = 50 if MODE == "PREVIEW" else 100
    scene.render.fps = FPS
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = 0.263  # ~x1.2, cahaya putih dingin

    world = bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = \
        hex_ke_linear(PALET["slate"])
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.55

    cam_data = bpy.data.cameras.new("Kamera")
    cam = bpy.data.objects.new("Kamera", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = (0, -11.5, 2.1)
    cam_data.lens = 42
    cam.rotation_euler = (math.radians(90), 0, 0)

    sun_data = bpy.data.lights.new("Matahari", type="SUN")
    sun_data.energy = 2.6
    sun_data.color = (1.0, 0.98, 0.95)
    sun = bpy.data.objects.new("Matahari", sun_data)
    sun.rotation_euler = (math.radians(55), 0, math.radians(-25))
    scene.collection.objects.link(sun)

    jadwal, total_kata = hitung_jadwal()
    closing_awal = jadwal[-1][1] + 1
    closing_akhir = closing_awal + 3 * FPS - 1
    scene.frame_start = 1
    scene.frame_end = closing_akhir

    judul_z_standar = 4.6
    sub_z = 0.52

    for i, seg in enumerate(SEGMEN):
        awal, akhir, durasi, kata = jadwal[i]
        kol = bpy.data.collections.new(f"Segmen_{i+1:02d}")
        scene.collection.children.link(kol)

        flag = FLAG_LINGKUNGAN.get(seg["ilustrasi"], {})
        lingkungan_dasar(kol, seg["latar"], seg["aksen"], str(i + 1), **flag)
        elemen = ILUSTRASI[seg["ilustrasi"]](kol, seg["aksen"])

        karakter = buat_karakter(kol, seg["pose"])
        z0 = seg["pose"][4]
        for f, dz in [(awal, 0.0), ((awal + akhir) // 2, 0.07), (akhir, 0.0)]:
            karakter.location.z = z0 + dz
            karakter.keyframe_insert("location", frame=f)

        # judul kinetik pop-in, ukuran adaptif panjang judul
        judul = seg["judul"]
        ukuran = 0.62 if len(judul) <= 16 else 0.52 if len(judul) <= 22 \
            else 0.44
        warna_judul = "slate" if seg["latar"] == "putih" else "putih"
        t = teks(f"judul_{i+1}", judul,
                 (0, 0.6, seg.get("judul_z", judul_z_standar)), ukuran,
                 warna_judul, kol, lebar=3.6)
        t.scale = (0.6, 0.6, 0.6)
        t.keyframe_insert("scale", frame=awal)
        t.scale = (1.0, 1.0, 1.0)
        t.keyframe_insert("scale", frame=min(awal + 12, akhir))

        # subtitle pill frasa kunci
        sz = seg.get("sub_z", sub_z)
        bar_bulat(f"sub_latar_{i+1}", (0, -1.25, sz), 3.5, 0.36,
                  "slate", kol)
        teks(f"subtitle_{i+1}", seg["subtitle"], (0, -1.38, sz), 0.24,
             "putih", kol, lebar=3.0)

        # elemen ilustrasi masuk bertahap (scale stagger)
        for j, obj in enumerate(elemen):
            skala_asli = tuple(obj.scale)
            obj.scale = tuple(s * 0.001 for s in skala_asli)
            obj.keyframe_insert("scale", frame=awal)
            obj.scale = skala_asli
            obj.keyframe_insert("scale",
                                frame=min(awal + 14 + j * 4, akhir))

        for obj in kol.objects:
            obj.hide_render = True
            obj.keyframe_insert("hide_render", frame=1)
            obj.hide_render = False
            obj.keyframe_insert("hide_render", frame=awal)
            obj.hide_render = True
            obj.keyframe_insert("hide_render", frame=akhir + 1)

        # kamera push-in halus per segmen
        cam.location = (0, -11.5, 2.1)
        cam.keyframe_insert("location", frame=awal)
        cam.location = (0, -10.85, 2.1)
        cam.keyframe_insert("location", frame=akhir)

    # ---- closing: logo lentera emas 2.5D kanan bawah 3 detik ----
    kol = bpy.data.collections.new("Closing")
    scene.collection.children.link(kol)
    lingkungan_dasar(kol, "slate", "emas", "closing", arch=True, pilar=True,
                     awan_ada=True)
    buat_karakter(kol, ((-1.05, -0.35, 0.88), (1.18, -0.48, 2.02),
                        0.05, 0.0, 0.0))
    teks("judul_closing", "Lentera Sebelum Subuh",
         (0, 0.6, judul_z_standar), 0.44, "emas", kol, lebar=3.6)
    logo = bidang_gambar("logo_penutup", LOGO_PATH, (1.78, -1.1, 0.62), 1.05,
                         kol)
    skala_logo = tuple(logo.scale)
    logo.scale = tuple(s * 0.001 for s in skala_logo)
    logo.keyframe_insert("scale", frame=closing_awal)
    logo.scale = skala_logo
    logo.keyframe_insert("scale", frame=closing_awal + 10)
    for obj in kol.objects:
        obj.hide_render = True
        obj.keyframe_insert("hide_render", frame=1)
        obj.hide_render = False
        obj.keyframe_insert("hide_render", frame=closing_awal)
    cam.location = (0, -11.5, 2.1)
    cam.keyframe_insert("location", frame=closing_awal)
    cam.keyframe_insert("location", frame=closing_akhir)

    print(f"FILM {FORMAT} {RES_X}x{RES_Y} MODE={MODE} kata_total={total_kata} "
          f"frame_vo={jadwal[-1][1]} frame_total={closing_akhir}")
    for i, (awal, akhir, durasi, kata) in enumerate(jadwal):
        print(f"SEGMEN {i+1:02d} {SEGMEN[i]['judul']}: {kata} kata, "
              f"{durasi:.1f} detik, frame {awal}-{akhir}")

    if MODE == "PREVIEW":
        outdir = os.path.join(BASE, "preview")
        os.makedirs(outdir, exist_ok=True)
        scene.render.image_settings.file_format = "PNG"
        pilihan = os.environ.get("MG_SEGMEN", "")
        mau = {int(x) for x in pilihan.split(",") if x.strip()} \
            if pilihan else set(range(1, len(SEGMEN) + 2))
        for i, (awal, akhir, _, _) in enumerate(jadwal, 1):
            if i not in mau:
                continue
            scene.frame_set((awal + akhir) // 2)
            scene.render.filepath = os.path.join(outdir, f"segmen-{i:02d}.png")
            bpy.ops.render.render(write_still=True)
            print("PREVIEW:", scene.render.filepath)
        if len(SEGMEN) + 1 in mau:
            scene.frame_set(closing_awal + 20)
            scene.render.filepath = os.path.join(outdir, "closing.png")
            bpy.ops.render.render(write_still=True)
            print("PREVIEW:", scene.render.filepath)
    elif os.environ.get("MG_FRAME_START"):
        # Render potongan (chunk) untuk GitHub Actions: PNG per frame
        awal = int(os.environ["MG_FRAME_START"])
        akhir = int(os.environ["MG_FRAME_END"])
        outdir = os.path.join(BASE, "hasil", "frames")
        os.makedirs(outdir, exist_ok=True)
        scene.frame_start = awal
        scene.frame_end = akhir
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = os.path.join(outdir, "frame_")
        bpy.ops.render.render(animation=True)
        print(f"CHUNK: frame {awal}-{akhir} -> {outdir}")
    else:
        outdir = os.path.join(BASE, "hasil")
        os.makedirs(outdir, exist_ok=True)
        scene.render.image_settings.file_format = "FFMPEG"
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
        scene.render.filepath = os.path.join(outdir, "film-lentera-sebelum-subuh.mp4")
        bpy.ops.render.render(animation=True)
        print("FULL:", scene.render.filepath)


if __name__ == "__main__":
    main()
