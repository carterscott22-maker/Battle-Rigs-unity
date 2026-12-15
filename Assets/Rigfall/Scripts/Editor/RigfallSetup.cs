using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

// Rigfall project setup (editor only).
// - Import settings: Operators and hold animations import as Humanoid, weapons/props/map pieces as no rig.
// - Menu "Rigfall > Hook Up Materials": makes one material per FBX from its <Name>_BaseColor.png and puts it on the model.
// - Menu "Rigfall > Build Showcase Scene": lays out every Operator (holding the Warden), weapon, gadget and map piece.
public class RigfallImportSettings : AssetPostprocessor
{
    void OnPreprocessModel()
    {
        if (!assetPath.StartsWith("Assets/Rigfall/Art/")) return;
        var mi = (ModelImporter)assetImporter;
        bool human = assetPath.Contains("/Operators/") || assetPath.Contains("/Animations/");
        if (human)
        {
            mi.animationType = ModelImporterAnimationType.Human;
            mi.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
        }
        else
        {
            mi.animationType = ModelImporterAnimationType.None;
            mi.importAnimation = false;
        }
        mi.importCameras = false;
        mi.importLights = false;
    }
}

public static class RigfallSetup
{
    const string Art = "Assets/Rigfall/Art";
    const string MatDir = "Assets/Rigfall/Art/Materials";
    const float OperatorHeight = 1.35f;

    [MenuItem("Rigfall/Hook Up Materials")]
    public static void HookUpMaterials()
    {
        if (!AssetDatabase.IsValidFolder(MatDir)) AssetDatabase.CreateFolder(Art, "Materials");
        bool urp = GraphicsSettings.defaultRenderPipeline != null;
        Shader shader = Shader.Find(urp ? "Universal Render Pipeline/Lit" : "Standard");
        int count = 0;
        foreach (string folder in new[] { "Operators", "Weapons", "Map" })
        {
            foreach (string guid in AssetDatabase.FindAssets("t:Model", new[] { $"{Art}/{folder}" }))
            {
                string path = AssetDatabase.GUIDToAssetPath(guid);
                string name = Path.GetFileNameWithoutExtension(path);
                string png = $"{Art}/{folder}/{name}_BaseColor.png";
                var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(png);
                if (tex == null) continue;

                string matPath = $"{MatDir}/M_{name}.mat";
                var mat = AssetDatabase.LoadAssetAtPath<Material>(matPath);
                if (mat == null) { mat = new Material(shader); AssetDatabase.CreateAsset(mat, matPath); }
                mat.shader = shader;
                if (mat.HasProperty("_BaseMap")) mat.SetTexture("_BaseMap", tex);
                if (mat.HasProperty("_MainTex")) mat.SetTexture("_MainTex", tex);
                if (mat.HasProperty("_Smoothness")) mat.SetFloat("_Smoothness", 0.15f);
                if (mat.HasProperty("_Glossiness")) mat.SetFloat("_Glossiness", 0.15f);
                EditorUtility.SetDirty(mat);

                // Point every material slot inside the FBX at this one material.
                var mi = (ModelImporter)AssetImporter.GetAtPath(path);
                foreach (var m in AssetDatabase.LoadAllAssetsAtPath(path).OfType<Material>())
                    mi.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), m.name), mat);
                mi.SaveAndReimport();
                count++;
            }
        }
        AssetDatabase.SaveAssets();
        Debug.Log($"Rigfall: hooked up {count} materials ({(urp ? "URP Lit" : "Standard")}).");
    }

    [MenuItem("Rigfall/Build Showcase Scene")]
    public static void BuildShowcase()
    {
        HookUpMaterials();
        var scene = EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects, NewSceneMode.Single);

        var ground = GameObject.CreatePrimitive(PrimitiveType.Plane);
        ground.name = "Ground"; ground.transform.localScale = new Vector3(3f, 1f, 2f); ground.transform.position = new Vector3(6f, 0f, 2f);

        // Row 1: Operators, each holding the Warden.
        var controller = MakeHoldController("ANIM_Hold_Rifle");
        string[] ops = { "Jax", "Juno", "Brask", "Cable" };
        for (int i = 0; i < ops.Length; i++)
        {
            var op = Place($"{Art}/Operators/OP_{ops[i]}.fbx", new Vector3(i * 1.5f, 0f, 0f));
            if (op == null) continue;
            FitHeight(op, OperatorHeight);
            op.transform.rotation = Quaternion.Euler(0f, 180f, 0f);   // face the camera
            var anim = op.GetComponent<Animator>();
            if (anim != null && controller != null)
            {
                anim.runtimeAnimatorController = controller;
                var gun = Place($"{Art}/Weapons/WP_Warden.fbx", Vector3.zero);
                if (gun != null)
                {
                    gun.transform.SetParent(op.transform, false);
                    var hold = op.AddComponent<RigfallWeaponHold>();
                    hold.weapon = gun.transform;
                    hold.preset = (RigfallWeaponHold.OperatorPreset)System.Enum.Parse(typeof(RigfallWeaponHold.OperatorPreset), ops[i]);
                    hold.weaponType = RigfallWeaponHold.WeaponPreset.Warden;
                }
            }
        }

        // Row 2: weapons. Row 3: gadget props. Row 4: map pieces.
        string[] guns = { "Warden", "Wasp", "Bulldog", "Magpie", "Bonfire", "Longshot" };
        for (int i = 0; i < guns.Length; i++)
            Lay(Place($"{Art}/Weapons/WP_{guns[i]}.fbx", new Vector3(i * 1.1f, 0.1f, 2f)), 90f);
        string[] props = { "Frag", "ArcKnife", "Hook", "Beacon", "Mine", "Rocket" };
        for (int i = 0; i < props.Length; i++)
            Lay(Place($"{Art}/Weapons/WP_{props[i]}.fbx", new Vector3(i * 0.7f, 0.15f, 3.2f)), 90f);
        string[] map = AssetDatabase.FindAssets("t:Model", new[] { $"{Art}/Map" })
            .Select(AssetDatabase.GUIDToAssetPath).OrderBy(p => p).ToArray();
        for (int i = 0; i < map.Length; i++)
            Place(map[i], new Vector3(i * 1.4f - 2f, 0f, 5.5f));

        var cam = Camera.main;
        if (cam != null)
        {
            cam.transform.position = new Vector3(4.5f, 6f, -6f);
            cam.transform.rotation = Quaternion.Euler(38f, 0f, 0f);
        }

        if (!AssetDatabase.IsValidFolder("Assets/Rigfall/Scenes")) AssetDatabase.CreateFolder("Assets/Rigfall", "Scenes");
        EditorSceneManager.SaveScene(scene, "Assets/Rigfall/Scenes/Showcase.unity");
        Debug.Log("Rigfall: built Assets/Rigfall/Scenes/Showcase.unity. Press Play to see the hold pose.");
    }

    static GameObject Place(string path, Vector3 pos)
    {
        var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(path);
        if (prefab == null) { Debug.LogWarning($"Rigfall: missing {path}"); return null; }
        var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
        go.transform.position = pos;
        return go;
    }

    // Lay a weapon or prop on its side, pointing right, so the row reads well from the camera.
    static void Lay(GameObject go, float yaw)
    {
        if (go != null) go.transform.rotation = Quaternion.Euler(0f, yaw, 0f);
    }

    static void FitHeight(GameObject go, float height)
    {
        var rs = go.GetComponentsInChildren<Renderer>();
        if (rs.Length == 0) return;
        var b = rs[0].bounds; foreach (var r in rs) b.Encapsulate(r.bounds);
        if (b.size.y > 0.001f) go.transform.localScale *= height / b.size.y;
    }

    // Animator Controller playing the hold clip with IK Pass on, so the left hand can reach the Support point.
    static AnimatorController MakeHoldController(string clipFile)
    {
        string fbx = $"{Art}/Animations/{clipFile}.fbx";
        var clip = AssetDatabase.LoadAllAssetsAtPath(fbx).OfType<AnimationClip>()
            .FirstOrDefault(c => !c.name.StartsWith("__preview__"));
        if (clip == null) { Debug.LogWarning($"Rigfall: no clip in {fbx}"); return null; }
        string path = $"{Art}/Animations/AC_{clipFile.Replace("ANIM_", "")}.controller";
        AssetDatabase.DeleteAsset(path);
        var ac = AnimatorController.CreateAnimatorControllerAtPath(path);
        var state = ac.layers[0].stateMachine.AddState(clip.name);
        state.motion = clip;
        var layers = ac.layers; layers[0].iKPass = true; ac.layers = layers;
        return ac;
    }
}
