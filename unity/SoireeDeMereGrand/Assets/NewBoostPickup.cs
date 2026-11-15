using UnityEngine;

// Gameplay only. Unity's Particle Systems and Animation component animate the visual.
public sealed class NewBoostPickup : MonoBehaviour
{
    public NewBoostKind Kind;
    public float Radius=1.05f;
    public bool Collected { get; private set; }

    public void Take()
    {
        Collected=true;
        gameObject.SetActive(false);
    }
}
