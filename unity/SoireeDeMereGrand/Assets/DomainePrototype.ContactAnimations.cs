using UnityEngine;

public sealed partial class DomainePrototype
{
    private HumanoidContactPose rubineContacts;
    private HumanoidContactPose grandmaContacts;
    private Transform grandmaLeftHand;

    private void RestoreContactAnimations()
    {
        rubineContacts?.Restore();
        grandmaContacts?.Restore();
    }

    private void UpdateContactAnimations()
    {
        if (rubine == null || rubineContacts == null) return;
        if (!IsPelerine && !hidden && !RoundEnded)
        {
            if (GardenRideActive && (gardenRide == GardenRide.Swing ||
                (Time.time - gardenRideStartedAt) / SlideDuration >= .45f))
            {
                Vector3 forward = rubine.transform.forward;
                Vector3 right = rubine.transform.right;
                rubineContacts.Sit(rubine.transform.position + Vector3.up * .22f, forward, right);
                Vector3 hands = rubine.transform.position + Vector3.up * .45f;
                if (gardenRide == GardenRide.Swing)
                {
                    rubineContacts.Hand(false, swingPivot.TransformPoint(new Vector3(-.265f, -1.08f, 0f)), hands - right);
                    rubineContacts.Hand(true, swingPivot.TransformPoint(new Vector3(.265f, -1.08f, 0f)), hands + right);
                }
                else
                {
                    rubineContacts.Hand(false, hands + forward * .22f - right * .22f, hands - right);
                    rubineContacts.Hand(true, hands + forward * .22f + right * .22f, hands + right);
                }
            }
            else if (heldFurniture != null)
            {
                Vector3 toward = heldFurniture.Body.bounds.center - rubine.transform.position;
                toward.y = 0f;
                if (toward.sqrMagnitude > .01f) rubine.transform.forward = toward.normalized;
                Vector3 hand = rubine.transform.position + Vector3.up * .82f;
                foreach (bool right in new[] { false, true })
                {
                    float sign = right ? 1f : -1f;
                    Vector3 target = heldFurniture.Body.ClosestPoint(hand + rubine.transform.right * (sign * .18f));
                    rubineContacts.Hand(right, target, hand - rubine.transform.forward * .4f + rubine.transform.right * sign);
                }
            }
        }
        UpdateHammerPose();
        UpdateWolfImpactPose();
    }
}
