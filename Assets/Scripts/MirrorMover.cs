using UnityEngine;
using UnityEngine.InputSystem;

public class MirrorMover : MonoBehaviour
{
    [SerializeField] bool mirror;              
    [SerializeField] float acceleration = 4f;  

    Animator animator;
    Rigidbody rb;
    InputAction move;
    InputAction sprint;

    Vector2 velocity;   

    [HideInInspector] public bool canMove = true;  
    [HideInInspector] public bool walkIntoDoor;     
    Vector3 startPosition;
    
    void Start()
    {
        animator = GetComponent<Animator>();
        rb = GetComponent<Rigidbody>();
        startPosition = transform.position;
        move = InputSystem.actions.FindAction("Move");
        sprint = InputSystem.actions.FindAction("Sprint");
        animator.SetBool("mirror", mirror);
    }

    void Update()
    {
        Vector2 input = move.ReadValue<Vector2>();
        if (walkIntoDoor)
        {
            input = Vector2.up;   
        }
        else if (!canMove)
        {
            input = Vector2.zero;
        }

        float run = 1f;
        if (sprint.IsPressed() && !walkIntoDoor)
        {
            run = 2f;
        }
        velocity = Vector2.MoveTowards(velocity, input * run, acceleration * Time.deltaTime);

        animator.SetFloat("velocityx", velocity.x);
        animator.SetFloat("velocityz", velocity.y);
    }
    void OnAnimatorMove()
    {
        Vector3 v = animator.velocity;
        v.y = rb.linearVelocity.y;
        rb.linearVelocity = v;
    }
    public void ResetToStart()
    {
        rb.linearVelocity = Vector3.zero;   
        rb.position = startPosition;        
        velocity = Vector2.zero;           
        animator.SetFloat("velocityx", 0f);
        animator.SetFloat("velocityz", 0f);
    }
}
