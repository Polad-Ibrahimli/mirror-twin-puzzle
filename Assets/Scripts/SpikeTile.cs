using UnityEngine;
public class SpikeTile : MonoBehaviour
{
    void OnTriggerEnter(Collider other)
    {
        if (other.GetComponent<MirrorMover>() == null) return; 

        GameManager.instance.ResetBoth("Spikes!");
    }
}
