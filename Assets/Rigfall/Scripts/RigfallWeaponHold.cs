using UnityEngine;

// Holds a Rigfall weapon (WP_*.fbx) in an Operator's hands.
// - The gun's position follows the right hand (plus a per-Operator offset measured in Blender).
// - The gun always points where the Operator faces, so it never tilts with the wrist.
// - The left hand is pulled onto the weapon's "Support" point with Unity's built-in humanoid IK.
//
// Setup (see Docs/RIGFALL_ART.md, "Weapon hold in Unity"):
// 1. Operator FBX: Rig = Humanoid. Weapon FBX: Rig = None.
// 2. Animator: play ANIM_Hold_Rifle (Warden, Wasp, Bulldog, Bonfire, Longshot) or ANIM_Hold_Pistol (Magpie) on an upper-body layer (Avatar Mask: arms, spine, head) with "IK Pass" ticked.
// 3. Put the weapon prefab as a child of the Operator, add this script to the Operator, drag the weapon in.
// 4. Pick the Operator in "Preset" and the gun in "Weapon Type". Fine-tune "Hand To Grip" in Play mode if needed.
[RequireComponent(typeof(Animator))]
public class RigfallWeaponHold : MonoBehaviour
{
    public enum OperatorPreset { Custom, Jax, Juno, Brask, Cable }
    public enum WeaponPreset { Warden, Wasp, Bulldog, Magpie, Bonfire, Longshot }

    [Tooltip("The weapon instance (WP_*.fbx). Its pivot must be the grip, barrel along +Z.")]
    public Transform weapon;

    [Tooltip("Fills Hand To Grip with the values measured for this Operator.")]
    public OperatorPreset preset = OperatorPreset.Jax;

    [Tooltip("Which gun this is. Each gun has its own measured grip offsets.")]
    public WeaponPreset weaponType = WeaponPreset.Warden;

    [Tooltip("From the right wrist to the weapon grip, in the Operator's own space (x right, y up, z forward), as a fraction of Operator height.")]
    public Vector3 handToGrip = new Vector3(-0.0281f, -0.0513f, 0.0656f);

    [Tooltip("Operator height in Unity units (art bible: 1.35).")]
    public float operatorHeight = 1.35f;

    [Range(0f, 1f)] public float leftHandWeight = 1f;

    Animator animator;
    Transform support;

    void OnValidate() { ApplyPreset(); }

    void Awake()
    {
        animator = GetComponent<Animator>();
        ApplyPreset();
        if (weapon != null) support = weapon.Find("Support");
    }

    void ApplyPreset()
    {
        // Measured in Blender on the +25% arm Operators (values = fraction of Operator height).
        // Brask's right arm rig was rebuilt from his left on 2026-12-09.
        if (weaponType == WeaponPreset.Warden)
        {
            switch (preset)
            {
                case OperatorPreset.Jax:   handToGrip = new Vector3(-0.0281f, -0.0513f, 0.0656f); break;
                case OperatorPreset.Juno:  handToGrip = new Vector3(-0.0150f, -0.0055f, 0.0655f); break;
                case OperatorPreset.Brask: handToGrip = new Vector3(-0.0299f, -0.0168f, 0.0249f); break;
                case OperatorPreset.Cable: handToGrip = new Vector3(-0.0410f, -0.0512f, 0.0881f); break;
            }
        }
        else if (weaponType == WeaponPreset.Wasp)
        {
            switch (preset)
            {
                case OperatorPreset.Jax:   handToGrip = new Vector3(-0.0245f, -0.0513f, 0.0656f); break;
                case OperatorPreset.Juno:  handToGrip = new Vector3(-0.0256f, -0.0419f, 0.0544f); break;
                case OperatorPreset.Brask: handToGrip = new Vector3(-0.0263f, -0.0168f, 0.0249f); break;
                case OperatorPreset.Cable: handToGrip = new Vector3(-0.0247f, -0.0565f, 0.0774f); break;
            }
        }
        else if (weaponType == WeaponPreset.Bulldog)
        {
            switch (preset)
            {
                case OperatorPreset.Jax:   handToGrip = new Vector3(-0.0255f, -0.0506f, 0.0661f); break;
                case OperatorPreset.Juno:  handToGrip = new Vector3(-0.0284f, -0.0419f, 0.0544f); break;
                case OperatorPreset.Brask: handToGrip = new Vector3(-0.0291f, -0.0168f, 0.0249f); break;
                case OperatorPreset.Cable: handToGrip = new Vector3(-0.0275f, -0.0565f, 0.0774f); break;
            }
        }
        else if (weaponType == WeaponPreset.Bonfire)
        {
            switch (preset)
            {
                case OperatorPreset.Jax:   handToGrip = new Vector3(-0.0299f, -0.0513f, 0.0656f); break;
                case OperatorPreset.Juno:  handToGrip = new Vector3(-0.0310f, -0.0419f, 0.0544f); break;
                case OperatorPreset.Brask: handToGrip = new Vector3(-0.0317f, -0.0168f, 0.0249f); break;
                case OperatorPreset.Cable: handToGrip = new Vector3(-0.0301f, -0.0565f, 0.0774f); break;
            }
        }
        else if (weaponType == WeaponPreset.Longshot)
        {
            switch (preset)
            {
                case OperatorPreset.Jax:   handToGrip = new Vector3(-0.0310f, -0.0513f, 0.0656f); break;
                case OperatorPreset.Juno:  handToGrip = new Vector3(-0.0321f, -0.0419f, 0.0544f); break;
                case OperatorPreset.Brask: handToGrip = new Vector3(-0.0328f, -0.0168f, 0.0249f); break;
                case OperatorPreset.Cable: handToGrip = new Vector3(-0.0312f, -0.0565f, 0.0774f); break;
            }
        }
        else if (weaponType == WeaponPreset.Magpie)
        {
            // Two-handed pistol grip: use ANIM_Hold_Pistol. Support = where Jax's left wrist sits.
            switch (preset)
            {
                case OperatorPreset.Jax:   handToGrip = new Vector3(-0.0221f, -0.0513f, 0.0656f); break;
                case OperatorPreset.Juno:  handToGrip = new Vector3(-0.0232f, -0.0419f, 0.0544f); break;
                case OperatorPreset.Brask: handToGrip = new Vector3(-0.0239f, -0.0168f, 0.0249f); break;
                case OperatorPreset.Cable: handToGrip = new Vector3(-0.0227f, -0.0566f, 0.0773f); break;
            }
        }
    }

    void OnAnimatorIK(int layerIndex)
    {
        if (weapon == null || animator == null) return;

        // Right wrist as the animation placed it this frame.
        Vector3 wrist = animator.GetIKPosition(AvatarIKGoal.RightHand);
        Quaternion facing = transform.rotation;

        weapon.SetPositionAndRotation(wrist + facing * (handToGrip * operatorHeight), facing);

        if (support == null) support = weapon.Find("Support");
        if (support != null)
        {
            animator.SetIKPositionWeight(AvatarIKGoal.LeftHand, leftHandWeight);
            animator.SetIKPosition(AvatarIKGoal.LeftHand, support.position);
            // Keep the animated wrist rotation: forcing it twists the gloves.
            animator.SetIKRotationWeight(AvatarIKGoal.LeftHand, 0f);
        }
    }
}
