"""Make the BF1 HE mortar deploy the FK96 field gun, through FrostyMcpPlugin.

usage: python apply_fk96.py vehicle   re-point the mortar's spawned vehicle (before Complete Bundles)
       python apply_fk96.py buffs     optional stronger gun stats (before Complete Bundles)
       python apply_fk96.py res       add the 6 animation RES (after EVERY Complete Bundles run)

Needs Frosty Editor open with your project and `pip install mcp`. Set FROSTY_MCP_SERVER to the path
of FrostyMcpPlugin's MCP_Server/mcp_frosty.py. Nothing is saved: press Ctrl+S, then Launch.
"""
import asyncio, json, os, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = os.environ.get("FROSTY_MCP_SERVER", "mcp_frosty.py")

HE = "Gameplay/Gadgets/Support/Mortar/Mortar_HE"
HE_PROJ = "75ac3b23-4d9c-88d1-baa4-52f32abfdd4d"   # VehicleProjectileEntityData
FK = "Gameplay/Vehicles/GER_FK96/GER_FK_96"
FK_VEHICLE = "214ce2ec-f614-455f-8a2e-87bae9dfebe2"  # VehicleEntityData
FIRING = "Gameplay/Vehicles/common/WeaponData/FieldGun_Shell_Firing"
FIRE_FUNC = "389adce5-0c93-4b83-a113-ba73e43da26c"  # FiringFunctionData
BULLET = "9243cc94-9bd7-4ed1-b8d4-33e0d01bedb2"     # BulletEntityData

FK_REF = {"ref_type": "External", "file_guid": "206bd00f-85f0-11e4-b1f0-b8d26a2e845e",
          "class_guid": "e7825334-17d9-3ba1-d59c-8497155b8dbb", "asset": FK}

EDITS = {
    "vehicle": [(HE, HE_PROJ, "Vehicle", FK_REF)],
    "buffs": [
        (FIRING, FIRE_FUNC, "FireLogic.ReloadInfoArray[0].ReloadTime", 2.0),
        (FIRING, FIRE_FUNC, "Shot.InitialSpeed", {"x": 0, "y": 0, "z": 450}),
        (FIRING, BULLET, "InitialSpeed", 450.0),
        (FIRING, BULLET, "Gravity", -5.0),
        (FIRING, FIRE_FUNC, "Ammo.MagazineCapacity", 2),
    ] + [(FK, FK_VEHICLE, f"{side}HealthZone.MaxHealth", 10000.0) for side in ("Front", "Rear", "Left", "Right")],
}

BUNDLE = "win32/gameplay/weapons/bundling/weaponsbundlecommon"
PREFIX = "gameplay/vehicles/ger_fk96/animtrackdata/"
RES = [PREFIX + "d3e076ba-94d2-42e9-ab91-937c06e982a6_" + part + "_fireanimation"
       for part in ("base", "basetop", "barrel", "barrelbase")]
RES += [PREFIX + "a5125ae2-d936-4ef2-9277-3e79a3f864c5_" + part for part in ("reloadbox", "reloadhandle")]


async def call(session, tool, **args):
    res = await session.call_tool(tool, args)
    text = "".join(getattr(c, "text", "") for c in res.content)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"success": False, "raw": text}


def show(value):
    return value.get("asset") if isinstance(value, dict) else value


async def main(mode):
    failures = 0
    params = StdioServerParameters(command=sys.executable, args=[SERVER])
    async with stdio_client(params) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            if mode == "res":
                for name in RES:
                    result = await call(s, "add_to_bundle", bundle=BUNDLE, kind="res", name=name)
                    ok = result.get("success")
                    failures += not ok
                    state = ("added" if result.get("added") else "already there") if ok else f"FAIL {result}"
                    print(f"{name.rsplit('/', 1)[-1]}: {state}")
            else:
                for asset, guid, path, value in EDITS[mode]:
                    target = {"name": asset, "class_guid": guid, "path": path}
                    old = (await call(s, "get_ebx_field", **target)).get("value")
                    result = await call(s, "set_ebx_field", value=json.dumps(value), **target)
                    new = (await call(s, "get_ebx_field", **target)).get("value")
                    ok = result.get("success")
                    failures += not ok
                    print(f"{asset.rsplit('/', 1)[-1]} {path}: {show(old)} -> {show(new)}" + ("" if ok else f"  FAIL {result}"))
    return 1 if failures else 0


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("vehicle", "buffs", "res"):
        sys.exit(__doc__)
    sys.exit(asyncio.run(main(sys.argv[1])))
