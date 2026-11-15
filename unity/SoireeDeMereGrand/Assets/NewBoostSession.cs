using System.Collections.Generic;
using UnityEngine;

public enum NewBoostKind { Cane, Hood, AlphaStone, AlphaHeart, CursedArm }
public enum NewBoostRole { Rubine, Wolf }

public sealed class NewBoostActorState
{
    public string Id;
    public NewBoostRole Role;
    public int Canes, Hoods, AlphaStones, AlphaHearts, CursedArms;
    public float PelerineUntil, InvisibleUntil, AlphaUntil, HeartUntil;
}

// Match rules, independent of the art and controls used for each playable character.
public sealed class NewBoostSession
{
    readonly Dictionary<string, NewBoostActorState> actors=new Dictionary<string, NewBoostActorState>();
    public string ExclusiveAlphaOwner { get; private set; }
    public bool NightActive { get; private set; }

    public NewBoostActorState Register(string id, NewBoostRole role)
    {
        if(string.IsNullOrEmpty(id))return null;
        if(!actors.TryGetValue(id,out var actor))
        {
            actor=new NewBoostActorState{Id=id,Role=role};actors.Add(id,actor);
        }
        return actor.Role==role?actor:null;
    }
    public NewBoostActorState Actor(string id)
        => id!=null && actors.TryGetValue(id,out var actor)?actor:null;

    public void BeginNight()
    {
        NightActive=true;ExclusiveAlphaOwner=null;
    }
    public void EndNight()
    {
        NightActive=false;ExclusiveAlphaOwner=null;
        foreach(var actor in actors.Values){actor.AlphaUntil=0;actor.HeartUntil=0;}
    }
    public bool Collect(string id,NewBoostKind kind,float now)
    {
        var actor=Actor(id);if(actor==null)return false;
        if(actor.Role==NewBoostRole.Rubine)
        {
            if(kind==NewBoostKind.Cane){actor.Canes++;return true;}
            // One wearable cape at a time. It stays equipped through the
            // invisibility effect and is lost when that effect expires.
            if(kind==NewBoostKind.Hood)
            {
                if(actor.Hoods>0 || now<actor.InvisibleUntil)return false;
                actor.Hoods=1;return true;
            }
            return false;
        }
        if(kind==NewBoostKind.AlphaStone){actor.AlphaStones++;return true;}
        if(kind==NewBoostKind.AlphaHeart){actor.AlphaHearts++;return true;}
        if(kind==NewBoostKind.CursedArm){actor.CursedArms++;return true;}
        return false;
    }
    public bool ActivateCane(string id,float now)
    {
        var actor=Actor(id);
        if(actor==null || actor.Role!=NewBoostRole.Rubine || actor.Canes<1 || now<actor.PelerineUntil)return false;
        actor.Canes--;actor.PelerineUntil=now+30f;actor.InvisibleUntil=0;return true;
    }
    public bool ActivateHood(string id,float now)
    {
        var actor=Actor(id);
        if(actor==null || actor.Role!=NewBoostRole.Rubine || actor.Hoods<1 || now<actor.PelerineUntil || now<actor.InvisibleUntil)return false;
        actor.Hoods--;actor.InvisibleUntil=now+10f;return true;
    }
    public bool ActivateAlphaStone(string id,float now)
        => ActivateWolf(id,now,false);
    public bool ActivateAlphaHeart(string id,float now)
        => ActivateWolf(id,now,true);
    public bool ActivateCursedArm(string id,float now)
    {
        var actor=Actor(id);
        if(actor==null || actor.Role!=NewBoostRole.Wolf || !NightActive ||
           ExclusiveAlphaOwner!=null || actor.CursedArms<1)return false;
        actor.CursedArms--;
        ExclusiveAlphaOwner=id;
        actor.AlphaUntil=float.PositiveInfinity;
        actor.HeartUntil=0;
        return true;
    }
    bool ActivateWolf(string id,float now,bool heart)
    {
        var actor=Actor(id);
        if(actor==null || actor.Role!=NewBoostRole.Wolf || !NightActive ||
           ExclusiveAlphaOwner!=null || (heart?actor.AlphaHearts:actor.AlphaStones)<1)return false;
        if(heart){actor.AlphaHearts--;actor.AlphaUntil=now+15f;actor.HeartUntil=now+15f;}
        else {actor.AlphaStones--;actor.AlphaUntil=now+20f;actor.HeartUntil=0;}
        return true;
    }
    public bool IsPelerine(string id,float now){var a=Actor(id);return a!=null && now<a.PelerineUntil;}
    public bool IsInvisible(string id,float now){var a=Actor(id);return a!=null && now<a.InvisibleUntil && !IsPelerine(id,now);}
    public bool IsAlpha(string id,float now)
    {
        var actor=Actor(id);
        return actor!=null && actor.Role==NewBoostRole.Wolf && NightActive &&
               (ExclusiveAlphaOwner==null || ExclusiveAlphaOwner==id) &&
               (ExclusiveAlphaOwner==id || now<actor.AlphaUntil);
    }
    public float SpeedMultiplier(string id,float now)
    {
        var actor=Actor(id);
        return IsAlpha(id,now) && ExclusiveAlphaOwner==null && now<actor.HeartUntil?2f:1f;
    }
}
