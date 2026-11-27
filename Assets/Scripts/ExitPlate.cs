using UnityEngine;
public class ExitPlate : MonoBehaviour
{
    public Color closedColor = Color.red;
    public Color openColor = Color.green;

    public Renderer door;                                       
    public Color doorLockedGlow = new Color(0.6f, 0.04f, 0.02f); 
    public Color doorOpenGlow = new Color(0.2f, 2.6f, 0.7f);     

    [HideInInspector] public bool occupied;   

    Material mat;
    Material doorMat;     
    Light doorLight;    

    void Start()
    {
        mat = GetComponent<Renderer>().material;
        mat.color = closedColor;

        if (door == null) door = FindNearestDoor();
        if (door != null)
        {
            foreach (Material m in door.materials)
            {
                if (m.name.StartsWith("ArchVoid")) doorMat = m;
            }
            GameObject lightObject = new GameObject("DoorLight");
            lightObject.transform.SetParent(door.transform, false);
            lightObject.transform.position = door.bounds.center + new Vector3(0f, -0.3f, -0.6f);
            doorLight = lightObject.AddComponent<Light>();
            doorLight.type = LightType.Point;
            doorLight.range = 3.5f;
            doorLight.shadows = LightShadows.None;

            SetDoorGlow(doorLockedGlow, 1f);
        }
    }
    public void Open()
    {
        mat.color = openColor;
        mat.EnableKeyword("_EMISSION");                  
        mat.SetColor("_EmissionColor", openColor * 2f); 
        SetDoorGlow(doorOpenGlow, 3f);
    }
    public void Flash()
    {
        SetDoorGlow(doorOpenGlow * 2.5f, 6f);
    }
    void SetDoorGlow(Color glow, float lightIntensity)
    {
        if (doorMat != null)
        {
            doorMat.SetColor("_BaseColor", Color.black);
            doorMat.EnableKeyword("_EMISSION");
            doorMat.SetColor("_EmissionColor", glow);
        }
        if (doorLight != null)
        {
            doorLight.color = glow.maxColorComponent > 0f ? glow / glow.maxColorComponent : glow;
            doorLight.intensity = lightIntensity;
        }
    }
    Renderer FindNearestDoor()
    {
        Renderer best = null;
        float bestDistance = float.MaxValue;
        foreach (Renderer r in FindObjectsByType<Renderer>())
        {
            bool isDoor = false;
            foreach (Material m in r.sharedMaterials)
            {
                if (m != null && m.name == "ArchVoid") isDoor = true;
            }
            if (!isDoor) continue;

            float distance = Vector3.Distance(r.bounds.center, transform.position);
            if (distance < bestDistance)
            {
                bestDistance = distance;
                best = r;
            }
        }
        return best;
    }
    void OnTriggerEnter(Collider other)
    {
        if (other.GetComponent<MirrorMover>() == null) return;
        occupied = true;
        GameManager.instance.CheckWin();
    }

    void OnTriggerExit(Collider other)
    {
        if (other.GetComponent<MirrorMover>() == null) return;
        occupied = false;
    }
}
