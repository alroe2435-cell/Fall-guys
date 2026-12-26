#!/usr/bin/env python3
import csv, io, json, subprocess, sys, tempfile, unittest, importlib.util
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"tools"/"unity_script_crosswalk.py"
spec=importlib.util.spec_from_file_location("unity_script_crosswalk",SCRIPT)
crosswalk=importlib.util.module_from_spec(spec)
spec.loader.exec_module(crosswalk)

class ScriptCrosswalkTest(unittest.TestCase):
    def test_unity_dll_file_id_known_vectors(self):
        self.assertEqual(crosswalk.unity_dll_script_file_id("", "SteamVR_Render"), -47127218)
        self.assertEqual(crosswalk.unity_dll_script_file_id("VRTK", "VRTK_SDKManager"), 25838710)
        self.assertEqual(crosswalk.unity_dll_script_file_id("", "officefakescript"), -1304359839)

    def run_tool(self, root, unity, csharp, out):
        result=subprocess.run([sys.executable,str(SCRIPT),"--unity",str(unity),
            "--csharp",str(csharp),"--out",str(out)],check=False,capture_output=True,text=True)
        if result.returncode:
            raise AssertionError("crosswalk stderr:\\n"+result.stderr+"\\nstdout:\\n"+result.stdout)
        return result

    def test_source_script_name_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); unity=root/"UnityProject"; assets=unity/"Assets"/"Scripts"
            assets.mkdir(parents=True); csharp=root/"RecoveredCSharp"; src=csharp/"Game"; src.mkdir(parents=True)
            out=root/"report"; guid="0123456789abcdef0123456789abcdef"
            (assets/"PlayerController.cs.meta").write_text(f"fileFormatVersion: 2\nguid: {guid}\n")
            (unity/"Assets"/"Sample.prefab").write_text(
                "--- !u!1 &100\nGameObject:\n  m_Component:\n  - component: {fileID: 200}\n  m_Name: Player\n"
                "--- !u!114 &200\nMonoBehaviour:\n  m_GameObject: {fileID: 100}\n"
                f"  m_Script: {{fileID: 11500000, guid: {guid}, type: 3}}\n")
            (csharp/"Game.csproj").write_text("<Project><PropertyGroup><AssemblyName>Game.Runtime</AssemblyName></PropertyGroup></Project>")
            (src/"PlayerController.cs").write_text("namespace Game.Player;\npublic class PlayerController { }\n")
            result=self.run_tool(root,unity,csharp,out)
            summary=json.loads((out/"script-crosswalk-summary.json").read_text())
            with (out/"unity-monobehaviour-script-crosswalk.csv").open(newline="",encoding="utf-8") as f:
                rows=list(csv.DictReader(f))
            self.assertEqual(summary["components_by_match_status"]["script_asset_and_type_name_match"],1)
            self.assertEqual(rows[0]["game_object"],"Player")
            self.assertEqual(rows[0]["candidate_assemblies"],"Game.Runtime")
            self.assertIn("EVIDENCE_CROSSWALK_COMPLETE_NOT_UNITY_VALIDATED",result.stdout)

    def test_dll_guid_and_file_id_resolve_exact_type(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); unity=root/"UnityProject"; assets=unity/"Assets"/"Plugins"
            assets.mkdir(parents=True); csharp=root/"RecoveredCSharp"/"MT.FGClient"
            src=csharp/"FGClient"; src.mkdir(parents=True); out=root/"report"
            guid="abcdef0123456789abcdef0123456789"
            (assets/"MT.FGClient.dll.meta").write_text(f"fileFormatVersion: 2\nguid: {guid}\n")
            (unity/"Assets"/"Sample.unity").write_text(
                "--- !u!1 &10\nGameObject:\n  m_Component:\n  - component: {fileID: 20}\n  m_Name: HUD\n"
                "--- !u!114 &20\nMonoBehaviour:\n  m_GameObject: {fileID: 10}\n"
                f"  m_Script: {{fileID: {crosswalk.unity_dll_script_file_id('FGClient', 'ClientGameManager')}, guid: {guid}, type: 3}}\n")
            (csharp/"MT.FGClient.csproj").write_text(
                "<Project><PropertyGroup><AssemblyName>MT.FGClient</AssemblyName></PropertyGroup></Project>")
            (src/"ClientGameManager.cs").write_text("namespace FGClient;\npublic class ClientGameManager { }\n")
            self.run_tool(root,unity,root/"RecoveredCSharp",out)
            summary=json.loads((out/"script-crosswalk-summary.json").read_text())
            with (out/"unity-monobehaviour-script-crosswalk.csv").open(newline="",encoding="utf-8") as f:
                rows=list(csv.DictReader(f))
            self.assertEqual(int(rows[0]["script_file_id"]),crosswalk.unity_dll_script_file_id("FGClient","ClientGameManager"))
            self.assertEqual(rows[0]["assembly_name"],"MT.FGClient")
            self.assertEqual(rows[0]["match_status"],"dll_fileid_exact_type_match",msg=f"row={rows[0]} summary={summary}")
            self.assertEqual(rows[0]["recovered_type_candidates"],"1")
            self.assertEqual(rows[0]["candidate_type_names"],"ClientGameManager")
            self.assertEqual(summary["assembly_references"]["MT.FGClient"]["recovered_type_candidates"],1)

if __name__=="__main__": unittest.main()
