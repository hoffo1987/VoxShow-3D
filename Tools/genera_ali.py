"""Ricostruisce solo i cinque materiali delle ali, lasciando intatta la mappa."""
import os
import sys

if __name__=="__main__":
    import unreal
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    try:
        from genera_bivio import wing_finishes
        wing_finishes()
        unreal.log("genera_ali: OK, finiture dei due corridoi")
    except Exception as error:
        unreal.log_error(f"genera_ali: ERRORE {error}")
        raise
    finally:
        if "--esci" in sys.argv:
            unreal.SystemLibrary.quit_editor()
