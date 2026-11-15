using UnityEngine;

public sealed class NewRubineCadaverObstacle : MonoBehaviour
{
    public string DeadRubineName;
    public Texture2D CardImage;
    [Min(0)] public int CollectedBronzeCoins;
    public bool CoinsRecovered;

    public int RecoverableCoins => CoinsRecovered ? 0 : CollectedBronzeCoins / 4;

    public void RecordDeath(string playerName, int collectedCoins, Texture2D portrait)
    {
        DeadRubineName = playerName;
        CollectedBronzeCoins = Mathf.Max(0, collectedCoins);
        if(portrait != null) CardImage = portrait;
        CoinsRecovered = false;
    }

    public int RecoverCoins()
    {
        if(CoinsRecovered) return 0;
        CoinsRecovered = true;
        return Mathf.Max(0, CollectedBronzeCoins / 4);
    }
}
