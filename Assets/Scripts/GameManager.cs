using System.Collections;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.SceneManagement;
using TMPro;

public class GameManager : MonoBehaviour
{
    public static GameManager instance;

    public MirrorMover player;      
    public MirrorMover twin;        
    public ExitPlate playerExit;    
    public ExitPlate twinExit;      
    public TMP_Text infoText;
    public TMP_Text winText;
    public int totalGems = 6;

    int gems;           
    bool exitsOpen;
    bool won;
    bool endingDone;   
    void Awake()
    {
        instance = this;
    }
    void Start()
    {
        if (winText != null) winText.gameObject.SetActive(false);
        ShowInfo();
    }
    void Update()
    {
        if (Keyboard.current != null && Keyboard.current.rKey.wasPressedThisFrame)
        {
            SceneManager.LoadScene(SceneManager.GetActiveScene().buildIndex);
        }
    }
    public void CollectGem()
    {
        gems++;
        Debug.Log("Gem collected: " + gems + " / " + totalGems);

        if (gems >= totalGems && !exitsOpen)
        {
            exitsOpen = true;         
            playerExit.Open();
            twinExit.Open();
        }
        ShowInfo();
        CheckWin();
    }
    public void ResetBoth(string reason)
    {
        if (won) return;
        player.ResetToStart();
        twin.ResetToStart();
        Debug.Log(reason + " Both back to the start.");
    }
    public void CheckWin()
    {
        if (won || !exitsOpen) return;

        if (playerExit.occupied && twinExit.occupied)
        {
            won = true;
            player.canMove = false;
            twin.canMove = false;
            Debug.Log("You win!");
            ShowInfo();
            StartCoroutine(WalkThroughPortals());
        }
    }
    IEnumerator WalkThroughPortals()
    {
        yield return new WaitForSeconds(0.5f);     
        player.walkIntoDoor = true;                 
        twin.walkIntoDoor = true;

        float timer = 0f;
        while (timer < 4f && (player.gameObject.activeSelf || twin.gameObject.activeSelf))
        {
            Disappear(player, playerExit);
            Disappear(twin, twinExit);
            timer += Time.deltaTime;
            yield return null;
        }

        player.gameObject.SetActive(false);         
        twin.gameObject.SetActive(false);
        endingDone = true;
        ShowInfo();
    }
    void Disappear(MirrorMover character, ExitPlate exit)
    {
        if (!character.gameObject.activeSelf) return;

        float doorFront = exit.door != null ? exit.door.bounds.min.z : exit.transform.position.z + 1.2f;
        if (character.transform.position.z > doorFront)
        {
            character.gameObject.SetActive(false);
            exit.Flash();
        }
    }
    void ShowInfo()
    {
        if (infoText == null || winText == null) return;

        infoText.text = Message();

        if (endingDone)
        {
            infoText.gameObject.SetActive(false);
            winText.text = "YOU WIN!\nPress R to play again";
            winText.gameObject.SetActive(true);
        }
    }
    string Message()
    {
        if (won) return "You made it!";
        if (exitsOpen) return "Portals open! Stand on both exits together.";
        return "Gems: " + gems + " / " + totalGems;
    }
}
