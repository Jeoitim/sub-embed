# Base VapourSynth script template - deband, sharpen, denoise, resize & subtitle rendering
import os
import sys
import vapoursynth as vs
core = vs.core

# 1. Load video (prefer ffms2, fall back to lsmash)
try:
    clip = core.ffms2.Source(source="{input_v}")
except AttributeError:
    try:
        clip = core.lsmas.LWLibavSource(source="{input_v}")
    except AttributeError:
        clip = core.ffms2.Source(source="{input_v}")

# 2. Horizontal flip
if {flip_horizontal}:
    clip = core.std.FlipHorizontal(clip)

# 3. Vertical flip
if {flip_vertical}:
    clip = core.std.FlipVertical(clip)

# 4. Denoise
denoise_opt = {denoise}
denoise_str = float({denoise_strength})
if "mvtools" in str(denoise_opt).lower():
    thsad_val = int(denoise_str * 200)
    sup = core.mv.Super(clip, pel=2, sharp=2)
    mv_b1 = core.mv.Analyse(sup, isb=True, delta=1, overlap=4)
    mv_f1 = core.mv.Analyse(sup, isb=False, delta=1, overlap=4)
    mv_b2 = core.mv.Analyse(sup, isb=True, delta=2, overlap=4)
    mv_f2 = core.mv.Analyse(sup, isb=False, delta=2, overlap=4)
    clip = core.mv.Degrain2(clip, super=sup, mvbw=mv_b1, mvfw=mv_f1, mvbw2=mv_b2, mvfw2=mv_f2, thsad=thsad_val)
elif "bm3d" in str(denoise_opt).lower():
    try:
        import mvsfunc
        clip = mvsfunc.BM3D(clip, sigma=denoise_str)
    except Exception:
        pass

# 5. Resize & Upsampling
scale = float({resize_scale})
super_res = {super_res}
if scale != 1.0:
    new_w = int(clip.width * scale)
    new_h = int(clip.height * scale)
    new_w = (new_w // 2) * 2
    new_h = (new_h // 2) * 2

    if scale > 1.0 and "znedi3" in str(super_res).lower():
        try:
            clip = core.znedi3.nnedi3(clip, field=0, dh=True)
            clip = core.std.Transpose(clip)
            clip = core.znedi3.nnedi3(clip, field=0, dh=True)
            clip = core.std.Transpose(clip)
            if scale != 2.0:
                clip = core.resize.Bicubic(clip, width=new_w, height=new_h)
        except Exception:
            clip = core.resize.Bicubic(clip, width=new_w, height=new_h)
    else:
        clip = core.resize.Bicubic(clip, width=new_w, height=new_h)

# 6. Sharpen
if {sharpen}:
    sharpen_str = float({sharpen_strength})
    clip = core.cas.CAS(clip, sharpness=sharpen_str)

# 7. Deband (native VapourSynth API first, AviSynth+ avscompat fallback)
if {deband}:
    deband_thr = int({deband_threshold})
    try:
        clip = core.neo_f3kdb.Deband(clip, range=16, y=deband_thr, cb=deband_thr, cr=deband_thr, grainy=0, grainc=0)
    except AttributeError:
        avs_f3kdb = os.path.join(r"{components_dir}", "vapoursynth", "plugins", "avs", "neo-f3kdb.dll")
        if os.path.exists(avs_f3kdb) and hasattr(core, "avs"):
            core.avs.LoadPlugin(path=avs_f3kdb)
            clip = core.avs.neo_f3kdb(clip, range=16, y=deband_thr, cb=deband_thr, cr=deband_thr, grainy=0, grainc=0)
        else:
            raise FileNotFoundError(f"Deband failed: neo-f3kdb plugin missing ({avs_f3kdb}).")

# 8. Subtitle rendering (native VapourSynth plugin first, AviSynth+ avscompat fallback)
sub_path = "{input_s}"
if sub_path and not sub_path.endswith("empty.srt"):
    sub_engine = {sub_engine}.lower() if {sub_engine} else "subtext"
    def load_dll_and_call(dll_filename, call_func):
        dll_path = os.path.join(r"{components_dir}", "vapoursynth", "plugins", "vsrepo", dll_filename)
        if not os.path.exists(dll_path):
            dll_path = os.path.join(r"{components_dir}", "vapoursynth", "plugins", dll_filename)
        if not os.path.exists(dll_path):
            raise FileNotFoundError(f"Subtitle rendering failed: required plugin missing (dll_path={dll_path}). Check the components directory.")
        try:
            core.std.LoadPlugin(path=dll_path)
        except Exception as e:
            raise RuntimeError(f"Subtitle rendering failed: could not load plugin ({dll_filename}): {e}")
        try:
            return call_func()
        except Exception as e:
            raise RuntimeError(f"Subtitle rendering failed for '{sub_path}': {e}")
    def load_avs_and_call(dll_filename, call_func):
        dll_path = os.path.join(r"{components_dir}", "vapoursynth", "plugins", "avs", dll_filename)
        if not os.path.exists(dll_path) or not hasattr(core, "avs"):
            raise FileNotFoundError(f"Subtitle rendering failed: AviSynth+ plugin missing (dll_path={dll_path}).")
        core.avs.LoadPlugin(path=dll_path)
        return call_func()
    if "assrender" in sub_engine:
        try:
            clip = core.assrender.TextSub(clip, file=sub_path)
        except AttributeError:
            try:
                clip = load_dll_and_call("assrender.dll", lambda: core.assrender.TextSub(clip, file=sub_path))
            except Exception:
                clip = load_avs_and_call("assrender.dll", lambda: core.avs.assrender(clip, sub_path))
        except Exception as e:
            raise RuntimeError(f"Subtitle rendering failed for '{sub_path}': {e}")
    elif "vsfiltermod" in sub_engine:
        try:
            clip = core.vsfm.TextSubMod(clip, file=sub_path)
        except AttributeError:
            try:
                clip = load_dll_and_call("VSFilterMod.dll", lambda: core.vsfm.TextSubMod(clip, file=sub_path))
            except Exception:
                clip = load_avs_and_call("VSFilterMod.dll", lambda: core.avs.TextSubMod(clip, sub_path))
        except Exception as e:
            raise RuntimeError(f"Subtitle rendering failed for '{sub_path}': {e}")
    else:
        try:
            clip = core.sub.TextFile(clip, file=sub_path)
        except AttributeError:
            clip = load_dll_and_call("subtext.dll", lambda: core.sub.TextFile(clip, file=sub_path))
        except Exception as e:
            raise RuntimeError(f"Subtitle rendering failed for '{sub_path}': {e}")

# 9. Output
clip.set_output()
