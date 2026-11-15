using System.Collections.Generic;
using UnityEngine;

public sealed class HingedModel : MonoBehaviour
{
    private readonly List<Transform> hinges = new();
    private readonly List<Quaternion> openRotations = new();

    private void Awake()
    {
        foreach (Transform part in GetComponentsInChildren<Transform>(true))
        {
            if (!part.name.Contains("charnière")) continue;
            hinges.Add(part);
            openRotations.Add(part.localRotation);
        }
        for (int i = 0; i < hinges.Count; i++) hinges[i].localRotation = Quaternion.identity;
    }

    public void SetOpen(bool open)
    {
        for (int i = 0; i < hinges.Count; i++)
            hinges[i].localRotation = Quaternion.Slerp(hinges[i].localRotation,
                open ? openRotations[i] : Quaternion.identity, 12f * Time.deltaTime);
    }
}
