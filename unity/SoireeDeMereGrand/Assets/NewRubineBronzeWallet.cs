using UnityEngine;

public sealed class NewRubineBronzeWallet : MonoBehaviour
{
    [SerializeField] private int coins;
    public int Coins => coins;

    public void AddCoins(int amount)
    {
        if(amount <= 0) return;
        coins = coins > int.MaxValue - amount ? int.MaxValue : coins + amount;
    }
}
