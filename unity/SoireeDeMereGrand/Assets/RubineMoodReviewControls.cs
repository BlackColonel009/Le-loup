using UnityEngine;

// Controls for the isolated review scene; real gameplay uses its own health and stamina.
public sealed class RubineMoodReviewControls : MonoBehaviour
{
    public RubineMoodController Moods;
    private void OnGUI()
    {
        GUILayout.BeginArea(new Rect(12,180,180,300),GUI.skin.box);
        GUILayout.Label("Rubine · "+Moods.Current);
        foreach(RubineMoodController.Mood mood in System.Enum.GetValues(typeof(RubineMoodController.Mood)))
            if(GUILayout.Button(mood.ToString())){Moods.AutomaticBlink=false;Moods.enabled=false;Moods.Apply(mood);}
        if(GUILayout.Button("Automatique")){Moods.ResetState();Moods.AutomaticBlink=true;Moods.enabled=true;}
        GUILayout.EndArea();
    }
}
