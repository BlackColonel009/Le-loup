using System.Collections.Generic;
using UnityEngine;

/// <summary>Contact poses layered over the imported Mixamo animation.</summary>
public sealed class HumanoidContactPose
{
    private readonly Dictionary<string, Transform> bones = new();
    private readonly Dictionary<Transform, Quaternion> rotations = new();
    private readonly Dictionary<Transform, Vector3> positions = new();

    public HumanoidContactPose(Transform model)
    {
        foreach (Transform bone in model.GetComponentsInChildren<Transform>(true))
        {
            string name = bone.name;
            int separator = name.LastIndexOf(':');
            if (separator >= 0) name = name.Substring(separator + 1);
            bones[name] = bone;
        }
    }

    public Transform Bone(string name) => bones.TryGetValue(name, out Transform bone) ? bone : null;

    public void LeanChest(Vector3 axis,float degrees)
    {
        Transform chest=Bone("Spine2")??Bone("Spine");
        if(chest==null)return;
        Remember(chest);chest.rotation=Quaternion.AngleAxis(degrees,axis)*chest.rotation;
    }

    public void Restore()
    {
        foreach (var pose in rotations) if (pose.Key != null) pose.Key.localRotation = pose.Value;
        foreach (var pose in positions) if (pose.Key != null) pose.Key.localPosition = pose.Value;
        rotations.Clear();
        positions.Clear();
    }

    private void Remember(Transform bone)
    {
        if (!rotations.ContainsKey(bone)) rotations.Add(bone, bone.localRotation);
    }

    public void Hand(bool right, Vector3 target, Vector3 bend)
    {
        string side = right ? "Right" : "Left";
        Solve(Bone(side + "Arm"), Bone(side + "ForeArm"), Bone(side + "Hand"), target, bend);
    }

    public void Sit(Vector3 hipPosition, Vector3 forward, Vector3 right)
    {
        Transform hips = Bone("Hips");
        if (hips == null) return;
        if (!positions.ContainsKey(hips)) positions.Add(hips, hips.localPosition);
        hips.position = hipPosition;
        foreach (bool rightLeg in new[] { false, true })
        {
            string side = rightLeg ? "Right" : "Left";
            float sign = rightLeg ? 1f : -1f;
            Vector3 ankle = hipPosition + right * (sign * .12f) + forward * .36f - Vector3.up * .33f;
            Solve(Bone(side + "UpLeg"), Bone(side + "Leg"), Bone(side + "Foot"), ankle,
                hipPosition + forward * 1.2f + right * (sign * .22f));
        }
    }

    private void Solve(Transform upper, Transform lower, Transform end, Vector3 target, Vector3 pole)
    {
        if (upper == null || lower == null || end == null) return;
        Remember(upper);
        Remember(lower);
        float a = Vector3.Distance(upper.position, lower.position);
        float b = Vector3.Distance(lower.position, end.position);
        if (a < .001f || b < .001f) return;
        Vector3 offset = target - upper.position;
        if (offset.sqrMagnitude < .000001f) return;
        Vector3 direction = offset.normalized;
        float distance = Mathf.Clamp(offset.magnitude, Mathf.Abs(a - b) + .001f, a + b - .001f);
        Vector3 bend = Vector3.ProjectOnPlane(pole - upper.position, direction).normalized;
        if (bend.sqrMagnitude < .01f) bend = Vector3.Cross(direction, Vector3.right).normalized;
        if (bend.sqrMagnitude < .01f) bend = Vector3.Cross(direction, Vector3.up).normalized;
        float along = (a * a + distance * distance - b * b) / (2f * distance);
        Vector3 elbow = upper.position + direction * along + bend * Mathf.Sqrt(Mathf.Max(0f, a * a - along * along));
        Vector3 reachable = upper.position + direction * distance;
        upper.rotation = Quaternion.FromToRotation(lower.position - upper.position, elbow - upper.position) * upper.rotation;
        lower.rotation = Quaternion.FromToRotation(end.position - lower.position, reachable - lower.position) * lower.rotation;
    }
}
