# Question 1

I have first taken in the regex input from the user. I have decomposed the constructs which were syntactic sugar and ensured that basic Syntax errors don't exist in the main input such as empty parenthesis, invalid operator usage etc.. These decomposed tokens have been combined together to form a new processed list. This is then converted to postfix using the stack approach.

I have defined an NFA and Fragment class. The fragment is defined exactly like the question said with 1 start and 1 final state.
The NFA class represents the state with all the transitions, and checks if the state I am on is accepting (final state).
I then construct the NFA using the Thompson's Construction method and then use epsilon closure to deal with epsilon transitions while converting my NFA to DFA.

I have also used the following conventions and assumptions:

\0 in my code represents epsilon while \1 represents the concatenation operator. I have used this as the alphabets in the question mentioned are printable ASCII characters so I used these non printable characters. The remaining symbols were explicitly mentioned in the problem so I kept them as they are.

In my code [a-\]] works without errors and considers ] to be the end value. I have also not put spaces in my output as the question  has said it wants a Strict csv format and the problem did not mention spaces as a requirement.


# Question 2

For problem 2 I have defined functions within the checkGrammar problem function exactly according to the specified grammar. I then just called those functions according to the grammar in the same specified order. 

Each function recursively calls the function it depends upon until we reach the the x_parse() function which is the terminal. The matching function then ensures token type and value type match the requirement to deal with Syntax Errors and added a description for them. 

I have a global dictionary called state which allows me to store the current position throughout my code. The entire function begins by trying to parse S->P and then continues recursively.