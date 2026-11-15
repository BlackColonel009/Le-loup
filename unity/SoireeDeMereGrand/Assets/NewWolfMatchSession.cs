using UnityEngine;

// One instance per match. All wolves must reference the same boost state.
public sealed class NewWolfMatchSession : MonoBehaviour
{
    NewBoostSession session;
    public NewBoostSession Session
    {
        get
        {
            if(session==null){session=new NewBoostSession();session.BeginNight();}
            return session;
        }
    }
}
