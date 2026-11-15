using UnityEngine;

// Moving target for Pèlerine's isolated combat scene. It never reads player input.
[RequireComponent(typeof(NewWolfPlayable))]
public sealed class NewPracticeWolfPatrol : MonoBehaviour
{
    [Range(.4f,2f)] public float HalfWidth=.85f;
    [Range(.2f,.8f)] public float AnalogStrength=.43f;
    NewWolfPlayable wolf;
    float centerX,pauseUntil;
    int direction=1;

    void Start()
    {
        wolf=GetComponent<NewWolfPlayable>();
        wolf.PracticeAI=true;
        centerX=transform.position.x;
    }
    void Update()
    {
        if(!wolf)return;
        if(wolf.PelerineStunRemaining>0 || Time.time<pauseUntil)
        {wolf.SimulatedInput=Vector2.zero;return;}
        if(direction>0 && transform.position.x>=centerX+HalfWidth ||
           direction<0 && transform.position.x<=centerX-HalfWidth)
        {direction=-direction;pauseUntil=Time.time+.45f;wolf.SimulatedInput=Vector2.zero;return;}
        wolf.SimulatedInput=new Vector2(direction*AnalogStrength,0);
    }
    void OnDisable(){if(wolf)wolf.SimulatedInput=Vector2.zero;}
}
