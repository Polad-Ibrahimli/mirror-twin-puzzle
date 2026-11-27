using UnityEngine;
public class RedCrystal : MonoBehaviour
{
    void OnCollisionEnter(Collision collision)
    {
        if (collision.gameObject.GetComponent<MirrorMover>() == null) return;  

        GameManager.instance.ResetBoth("Red crystal!");
    }
}
