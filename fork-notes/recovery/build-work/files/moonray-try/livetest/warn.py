import hou,sys
for f in sys.argv[1:]:
    try: hou.hipFile.load(f,suppress_save_prompt=True,ignore_load_warnings=False); print('CLEAN',f)
    except hou.LoadWarning as e: print('WARN',f,'\n',"_ui_ warnings:",str(e).count("_ui_"),"lines:",len(str(e).splitlines()),sorted({l.split(chr(34)+" ")[-1][:90] for l in str(e).splitlines()[3:]})[:8])
    except Exception as e: print('ERR',f,repr(e)[:300])
