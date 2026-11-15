using UnityEngine;

public sealed partial class DomainePrototype
{
    private sealed class Trap
    {
        public readonly string Name;
        public readonly Color Color;
        public readonly float Speed;
        public readonly float Duration;
        public GameObject Model;
        public Vector3 Position;
        public int Resistance;
        public bool Placed;
        public bool WolfInside;

        public Trap(string name, Color color, float speed, float duration)
        {
            Name = name;
            Color = color;
            Speed = speed;
            Duration = duration;
        }
    }

    private readonly Trap[] traps =
    {
        new Trap("Barrage", new Color(0.58f, 0.34f, 0.16f), 0.35f, 1.5f),
        new Trap("Plantes", new Color(0.48f, 0.63f, 0.19f), 0.50f, 2f),
        new Trap("Bain glacé", new Color(0.36f, 0.81f, 0.94f), 0f, 1.25f),
        new Trap("Billes", new Color(0.38f, 0.35f, 0.43f), 1f, 1.3f)
    };
    private const int MarbleTrapIndex = 3;
    private const int RequiredDistinctTraps = 3;
    private const float TrapRadius = 0.95f;
    private const int TrapResistance = 2;
    private int triggeredTrapTypes;
    private float trapEffectUntil;
    private float trapSpeed;
    private float nextTrapAttackAt;
    private float wolfSlideUntil;
    private Vector3 wolfSlideDirection;
    private Vector3 lastWolfTravelDirection;

    private float WolfTrapSpeed => Time.time < trapEffectUntil ? trapSpeed : 1f;
    private bool WolfSlipping => Time.time < wolfSlideUntil;

    private void ReadTrapControls()
    {
        for (int i = 0; i < MarbleTrapIndex; i++)
        {
            if (Input.GetKeyDown(KeyCode.Alpha1 + i)) PlaceTrap(i);
        }
        if (Input.GetKeyDown(KeyCode.B)) PlaceTrap(MarbleTrapIndex);
    }

    private void PlaceTrap(int index)
    {
        Trap trap = traps[index];
        if (hidden || IsPelerine || RoundEnded || trap.Placed) return;

        Vector3 position = rubine.transform.position;
        if (index == MarbleTrapIndex && !IsInHouse(position))
        {
            ShowNotice("Pose les billes à l’intérieur de la maison", 1.4f);
            return;
        }
        if (Physics.Raycast(position + Vector3.up * 0.25f, Vector3.down, out RaycastHit ground,
            0.6f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore) &&
            ground.collider != rubine)
            position.y = ground.point.y;
        foreach (Trap other in traps)
        {
            if (other.Model == null ||
                (other.Position - position).sqrMagnitude >= 4f * TrapRadius * TrapRadius)
                continue;
            ShowNotice("Éloigne-toi du piège déjà posé", 1.3f);
            return;
        }

        trap.Placed = true;
        trap.Resistance = TrapResistance;
        trap.Position = position;
        trap.Model = new GameObject(trap.Name);
        trap.Model.transform.SetParent(transform, false);
        trap.Model.transform.position = position;
        var baseSize = new Vector3(1.55f, 0.06f, 1.55f);
        Shape("Emprise", PrimitiveType.Cylinder, Vector3.up * 0.06f, baseSize,
            trap.Color, false, trap.Model.transform);

        if (index == 0)
        {
            Shape("Barrage de bois", PrimitiveType.Cube, Vector3.up * 0.25f,
                new Vector3(1.35f, 0.4f, 0.22f), trap.Color, false, trap.Model.transform);
        }
        else if (index == 1)
        {
            Shape("Plantes sauvages", PrimitiveType.Sphere, Vector3.up * 0.23f,
                new Vector3(0.85f, 0.49f, 0.95f), trap.Color, false, trap.Model.transform);
        }
        else if (index == MarbleTrapIndex)
        {
            for (int i = 0; i < 7; i++)
            {
                float angle = i * 2.4f;
                float radius = 0.16f + i * 0.085f;
                Vector3 bead = new Vector3(Mathf.Cos(angle) * radius, 0.15f, Mathf.Sin(angle) * radius);
                Color color = i % 3 == 0 ? Red : i % 3 == 1 ? EnchantedBlue : AlphaGold;
                Shape("Bille", PrimitiveType.Sphere, bead, Vector3.one * 0.15f, color,
                    false, trap.Model.transform);
            }
        }
        ShowNotice($"{trap.Name} posé · attire le Loup dessus", 1.5f);
    }

    private void CheckTrapContacts()
    {
        for (int i = 0; i < traps.Length; i++)
        {
            Trap trap = traps[i];
            if (trap.Model == null) continue;

            bool wasInside = trap.WolfInside;
            trap.WolfInside = WolfNearTrap(trap, TrapRadius);
            if (!trap.WolfInside || wasInside || IsAlpha) continue;

            if (i == MarbleTrapIndex)
            {
                wolfSlideUntil = Time.time + trap.Duration;
                wolfSlideDirection = lastWolfTravelDirection.sqrMagnitude > 0.01f
                    ? lastWolfTravelDirection : wolf.transform.forward;
            }
            else if (trap.Speed <= WolfTrapSpeed)
            {
                trapSpeed = trap.Speed;
                trapEffectUntil = Time.time + trap.Duration;
            }

            triggeredTrapTypes |= 1 << i;
            int count = TriggeredTrapCount();
            if (count >= RequiredDistinctTraps)
            {
                triggeredTrapTypes = 0;
                DamageWolf(1, "Trois pièges différents · le Loup perd ½ cœur");
            }
            else
            {
                ShowNotice($"{trap.Name} · {count}/{RequiredDistinctTraps} pièges différents", 1.4f);
            }
        }
    }

    private bool AttackNearbyTrap()
    {
        foreach (Trap trap in traps)
        {
            if (trap.Model == null || !WolfNearTrap(trap, TrapRadius)) continue;

            if (Time.time >= nextTrapAttackAt)
            {
                trap.Resistance--;
                nextTrapAttackAt = Time.time + 0.8f;
                if (trap.Resistance == 0)
                {
                    Destroy(trap.Model);
                    trap.Model = null;
                    ShowNotice($"Le Loup a détruit le piège · {trap.Name}", 1.4f);
                }
            }
            return true;
        }
        return false;
    }

    private bool WolfNearTrap(Trap trap, float range)
    {
        Vector3 offset = wolf.transform.position - trap.Position;
        if (Mathf.Abs(offset.y) > 0.65f) return false;
        offset.y = 0f;
        if (offset.sqrMagnitude > range * range) return false;
        return !Physics.Linecast(wolf.transform.position + Vector3.up * 0.62f,
            trap.Position + Vector3.up * 0.62f, Physics.DefaultRaycastLayers,
            QueryTriggerInteraction.Ignore);
    }

    private int TriggeredTrapCount()
    {
        int count = 0;
        for (int i = 0; i < traps.Length; i++)
        {
            if ((triggeredTrapTypes & (1 << i)) != 0) count++;
        }
        return count;
    }

    private void DrawTrapControls()
    {
        int available = IsInHouse(rubine.transform.position) ? traps.Length : MarbleTrapIndex;
        float width = Mathf.Min((Screen.width - 40f) / available, 135f);
        for (int i = 0; i < available; i++)
        {
            Trap trap = traps[i];
            var rect = new Rect(12f + i * (width + 4f), 79f, width, 31f);
            if (trap.Placed)
            {
                string resistance = trap.Model == null ? "détruit" : $"{trap.Resistance}/{TrapResistance}";
                GUI.Box(rect, $"{trap.Name} · {resistance}");
            }
            else if (GUI.Button(rect, $"{trap.Name} [{(i == MarbleTrapIndex ? "B" : (i + 1).ToString())}]"))
            {
                PlaceTrap(i);
            }
        }
        GUI.Label(new Rect(12f, 113f, 240f, 24f),
            $"Pièges différents subis · {TriggeredTrapCount()}/{RequiredDistinctTraps}");
    }

    private bool MoveSlippingWolf()
    {
        if (wolfSlideUntil <= 0f) return false;
        if (!WolfSlipping || IsAlpha)
        {
            StopWolfSlide();
            return false;
        }

        if (WolfTrapSpeed > 0f)
        {
            float timeRemaining = wolfSlideUntil - Time.time;
            float speed = Mathf.Lerp(0.65f, 3.5f, Mathf.Clamp01(timeRemaining / traps[MarbleTrapIndex].Duration));
            MoveWolf(wolfSlideDirection * (speed * WolfTrapSpeed * Time.deltaTime));
            if (dancingVisual != wolfVisual.transform)
                wolfVisual.transform.localRotation = Quaternion.Euler(0f, 0f,
                    Mathf.Sin(Time.time * 22f) * 26f);
        }
        return true;
    }

    private void StopWolfSlide()
    {
        if (wolfSlideUntil <= 0f) return;
        wolfSlideUntil = 0f;
        if (wolfVisual != null && dancingVisual != wolfVisual.transform)
            wolfVisual.transform.localRotation = Quaternion.identity;
    }

    private void ResetTraps()
    {
        foreach (Trap trap in traps)
        {
            Destroy(trap.Model);
            trap.Model = null;
            trap.Placed = false;
            trap.WolfInside = false;
            trap.Resistance = 0;
        }
        triggeredTrapTypes = 0;
        trapEffectUntil = 0f;
        nextTrapAttackAt = 0f;
        StopWolfSlide();
        lastWolfTravelDirection = Vector3.zero;
    }
}
