using System;
using System.Linq;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;

// The cursed wolf's supplied Mixamo skeleton and clips, separate from quadruped jaws.
public sealed class NewMutantAnimation : MonoBehaviour
{
    public NewWolfPlayable Owner;
    public AnimationClip Walk,Run,Swim,Roar,Flex,DieClip,Punch,Swipe,JumpAttack;
    public AnimationClip HurtClip;
    public bool Swimming;
    public bool Dead { get; private set; }
    public bool InPlaceClipsReady { get; private set; }
    public string CurrentMotion { get; private set; }="Repos";
    PlayableGraph graph;
    AnimationMixerPlayable mixer;
    AnimationClipPlayable[] plays;
    AnimationClip[] clips;
    static readonly string[] MotionNames={"Mutant Walking","Mutant Run","Nage","Mutant Roaring",
        "Mutant Flexing Muscles","Mutant Dying","Mutant Punch","Mutant Swiping","Jump Attack"};
    float gait,still,gestureTime,hurtTime=-1f;
    int gesture=-1,previousAttack;
    bool nextFlex;
    public float AttackLength(int kind)=>kind==3?JumpAttack.length:kind==2?Swipe.length:Punch.length;

    void Awake()
    {
        // These two derived clips remove the FBX hip travel that snapped backwards on each loop.
        var walk=Resources.LoadAll<AnimationClip>("MutantInPlace/Mutant_Walking_InPlace")
            .FirstOrDefault(c=>!c.name.StartsWith("__preview__"));
        var run=Resources.LoadAll<AnimationClip>("MutantInPlace/Mutant_Run_InPlace")
            .FirstOrDefault(c=>!c.name.StartsWith("__preview__"));
        InPlaceClipsReady=walk && run;
        if(!InPlaceClipsReady)Debug.LogError("MUTANT_INPLACE_CLIPS_MISSING");
        else Debug.Log("MUTANT_INPLACE_CLIPS_READY walk="+walk.length+" run="+run.length);
        if(walk)Walk=walk;
        if(run)Run=run;
        var alignedRoar=Resources.Load<AnimationClip>("MutantInPlace/Mutant_Roar_Aligned");
        var alignedFlex=Resources.Load<AnimationClip>("MutantInPlace/Mutant_Flex_Aligned");
        if(alignedRoar)Roar=alignedRoar;
        if(alignedFlex)Flex=alignedFlex;
        if(!HurtClip)HurtClip=Resources.LoadAll<AnimationClip>("RubineMoves/degats")
            .FirstOrDefault(c=>c.humanMotion && !c.name.StartsWith("__preview__"));
        clips=new[]{Walk,Run,Swim,Roar,Flex,DieClip,Punch,Swipe,JumpAttack,HurtClip};
        foreach(var c in clips)if(!c)throw new Exception("Mutant animation missing: "+name);
        var animator=GetComponentInChildren<Animator>(true);
        if(!animator)animator=gameObject.AddComponent<Animator>();
        graph=PlayableGraph.Create("Loup maléfique · animations fournies");
        graph.SetTimeUpdateMode(DirectorUpdateMode.GameTime);
        mixer=AnimationMixerPlayable.Create(graph,clips.Length);
        plays=new AnimationClipPlayable[clips.Length];
        for(int i=0;i<clips.Length;i++)
        {
            plays[i]=AnimationClipPlayable.Create(graph,clips[i]);plays[i].SetSpeed(0);
            graph.Connect(plays[i],0,mixer,i);mixer.SetInputWeight(i,i==0?1f:0f);
        }
        var output=AnimationPlayableOutput.Create(graph,"Mutant",animator);
        output.SetSourcePlayable(mixer);graph.Play();
    }
    void OnDestroy(){if(graph.IsValid())graph.Destroy();}
    void LateUpdate()
    {
        if(!Dead)return;
        var meshes=GetComponentsInChildren<SkinnedMeshRenderer>(true);
        float lowest=float.PositiveInfinity;
        foreach(var mesh in meshes)if(mesh.enabled)lowest=Mathf.Min(lowest,mesh.bounds.min.y);
        if(!float.IsInfinity(lowest))transform.position+=Vector3.up*Mathf.Clamp(.015f-lowest,-.25f,.25f);
    }
    public void RoarAfterTransformation(){still=0;nextFlex=true;BeginGesture(3);}
    public void Die(){Dead=true;BeginGesture(5);}
    public void PlayHurt(){if(HurtClip && !Dead){hurtTime=0;gesture=-1;}}
    void BeginGesture(int index){gesture=index;gestureTime=0;CurrentMotion=MotionNames[index];}
    void Update()
    {
        if(!Owner || !graph.IsValid())return;
        float dt=Time.deltaTime;
        if(Dead)
        {
            gestureTime=Mathf.Min(gestureTime+dt,DieClip.length);
            plays[5].SetTime(gestureTime);
            for(int i=0;i<clips.Length;i++)mixer.SetInputWeight(i,i==5?1f:0f);
            CurrentMotion="Mutant Dying";return;
        }
        if(hurtTime>=0)
        {
            hurtTime+=dt;
            plays[9].SetTime(Mathf.Min(hurtTime,HurtClip.length));
            BlendTo(9,dt,12f);
            CurrentMotion="Dégâts";
            if(hurtTime>=HurtClip.length)hurtTime=-1f;
            return;
        }
        if(Owner.MutantAttacking)
        {
            int attack=Owner.MutantAttackKind==3?8:Owner.MutantAttackKind==2?7:6;
            if(previousAttack!=attack){previousAttack=attack;gesture=-1;}
            plays[attack].SetTime(Mathf.Min(clips[attack].length,Owner.AttackElapsed));
            BlendTo(attack,dt,8f);
            CurrentMotion=MotionNames[attack];still=0;return;
        }
        previousAttack=0;
        if(Swimming)
        {
            gait=(gait+dt)%Mathf.Max(.01f,Swim.length);plays[2].SetTime(gait);
            BlendTo(2,dt,8f);
            CurrentMotion="Nage";still=0;gesture=-1;return;
        }
        if(Owner.Speed>.12f){still=0;gesture=-1;nextFlex=false;}
        else if(gesture<0)still+=dt;
        if(gesture<0 && still>=10f)
        {BeginGesture(nextFlex?4:3);nextFlex=!nextFlex;still=0;}
        if(gesture>=0)
        {
            gestureTime+=dt;
            plays[gesture].SetTime(Mathf.Min(clips[gesture].length,gestureTime));
            BlendTo(gesture,dt,6f);
            CurrentMotion=MotionNames[gesture];
            if(gestureTime>=clips[gesture].length)gesture=-1;
            return;
        }
        if(Owner.Speed>.12f)gait=(gait+dt*Mathf.Max(.2f,Owner.Speed/2.2f))%1f;
        plays[0].SetTime(gait*Walk.length);
        plays[1].SetTime(gait*Run.length);
        float run=Owner.RunWeight;
        for(int i=0;i<clips.Length;i++)
            mixer.SetInputWeight(i,Mathf.MoveTowards(mixer.GetInputWeight(i),
                i==0?1f-run:i==1?run:0f,dt*6f));
        CurrentMotion=Owner.Speed>.1f?(run>.5f?"Mutant Run":"Mutant Walking"):"Repos";
    }
    void BlendTo(int target,float dt,float rate)
    {
        for(int i=0;i<clips.Length;i++)
            mixer.SetInputWeight(i,Mathf.MoveTowards(mixer.GetInputWeight(i),i==target?1f:0f,dt*rate));
    }
}
