using UnityEngine;
public class Gem : MonoBehaviour
{
    public float spinSpeed = 90f;  
    void Update()
    {
        transform.Rotate(0f, spinSpeed * Time.deltaTime, 0f);
    }
    void OnTriggerEnter(Collider other)
    {
        if (other.GetComponent<MirrorMover>() == null) return;  

        GameManager.instance.CollectGem();
        Destroy(gameObject);
    }
}
