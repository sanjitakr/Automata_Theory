import sys

def error_printing(reason):
    sys.stderr.write(f"Parse Error: {reason}\n")
    sys.exit(1)

def preprocess_regex(regex):
    tokens=[]
    i=0
    n=len(regex)
    while i<n:
        char=regex[i]
        if char=='\\':
            if i+1<n:
                tokens.append(regex[i+1])
                i+=2
            else:
                error_printing("Trailing \\ in regex")
                
        elif char=='[':
            char_class=[]
            start=i
            i+=1

            while i<n and regex[i]!=']':
                if regex[i]=='\\' and i+1<n:
                    startc=regex[i+1]
                    nexti=i+2
                else:
                    startc=regex[i]
                    nexti=i+1

                if nexti<n and regex[i+1]=='-' and regex[nexti+1]!=']':
                    i_hyph=nexti
                    if i_hyph+1<n and regex[i_hyph+1]=='\\' and i_hyph+2<n:
                        end_c=regex[i_hyph+2]
                        new_i=i_hyph+3
                    else:
                        end_c=regex[i_hyph+1]
                        new_i=i_hyph+2

                    st_ord=ord(startc)
                    en_ord=ord(end_c)
                    small=min(st_ord,en_ord)
                    large=max(st_ord,en_ord)+1
                    for c in range(small,large):
                        char_class.append(chr(c))
                    i=new_i
                else:
                    char_class.append(startc)
                    i=nexti
                    
            if i<n:
                i+=1
                if not char_class:
                    error_printing("Empty character class")
                tokens.append('(')
                for index, c in enumerate(char_class):
                    if index>0:
                        tokens.append('|')
                    tokens.append(c)
                tokens.append(')')
            else:
                error_printing("Character class doesnt terminate")
        else:
            tokens.append(char)
            i+=1

    for j in range(len(tokens)-1):
        if tokens[j]=='(' and tokens[j+1]==')':
            error_printing("Empty parentheses")
    #print(tokens)
    construct_decompose=[]
    i=0

    while i<len(tokens):
        t=tokens[i]

        if t=='+' or t=='?' or t=='*':
            if len(construct_decompose)==0:
                error_printing("No preceding operand given")

            last=construct_decompose[-1]
            if last in {'*','+','?'}:
                error_printing("Multiple operators consecutively")
            if last=='|' or last=='(':
                error_printing("Operator is applied to another operator")
            if last==')':
                depth=0
                groupingt=[]
                while construct_decompose:
                    temp=construct_decompose.pop()
                    groupingt.insert(0, temp)
                    if temp==')':
                        depth+=1
                    elif temp=='(':
                        depth-=1
                        if depth==0:
                            break
                prev=groupingt

            else:
                temp=construct_decompose.pop()
                prev=[temp]

            if t=='?':
                construct_decompose.append('(')
                construct_decompose.extend(prev)
                construct_decompose.extend(['|','\0',')'])
            elif t=='+':
                construct_decompose.extend(prev)
                construct_decompose.extend(prev)
                construct_decompose.append('*')
            elif t=='*':
                construct_decompose.extend(prev)
                construct_decompose.append("*")
            i+=1
        else:
            construct_decompose.append(t)
            i+=1

    if  len(construct_decompose)==0:
        return []
    #print(construct_decompose)

    operators={'|','*','(',')'}
    result=[]
    for i in range(len(construct_decompose)):
        o1=construct_decompose[i]
        result.append(o1)

        if i+1<len(construct_decompose):
            o2=construct_decompose[i+1]
            if o1=='(' or o2==')' or o1=='|' or o2=='|':
                continue
            c1=0

            if o1!='(' and o1!='|':
                c1=1
            c2=0

            to_check_op=('|','*',')','*','?')
            if o2 not in to_check_op:
                c2=1
            
            if c1 and c2:
                result.append('\1')

    #print(result)
    return result

def convert_postfix(tokens):
    precedence={'|':1,'\1':2,'*':3,}
    output=[]
    stack=[]

    for token in tokens:

        if token=='(':
            stack.append(token)

        elif token==')':
            while stack and stack[-1]!='(':
                temp=stack.pop()
                output.append(temp)

            if not stack:
                error_printing("Parentheses don't match")
            stack.pop()

        elif token in precedence:
            while stack and stack[-1]!='(' and precedence.get(stack[-1],0)>=precedence[token]:
                output.append(stack.pop())
            stack.append(token)

        else:
            output.append(token)

    while stack:
        op=stack.pop()
        if op=='(':
            error_printing("Parentheses don't match")

        output.append(op)

    return output

nfa_id=0
class NFA:
    def __init__(self):
        global nfa_id
        self.nid=nfa_id
        nfa_id+=1
        self.transition=[]
        self.isfinal=False


class Fragment:
    def __init__(self, start, final):
        self.start=start
        self.final=final


def constructNFA(postfix):
    if not postfix:
        start=NFA()
        final=NFA()
        start.transition.append((None,final))
        final.isfinal=True
        return start,final
    
    stack=[]
    for token in postfix:
        if token not in ('|', '\1','*'):

            if token=='\0':
                current=None

            else:
                current=token

            s=NFA()
            f=NFA()
            s.transition.append((current,f))

            stack.append(Fragment(s,f))

        elif token=='*':
            if not stack:
                error_printing("Missing operand for *")
            current_fragment=stack.pop()
            s=NFA()
            f=NFA()
            s.transition.append((None,current_fragment.start))
            s.transition.append((None, f))
            current_fragment.final.transition.append((None,current_fragment.start))
            current_fragment.final.transition.append((None,f))
            stack.append(Fragment(s,f))

        elif token=='\1':

            if len(stack)<2:
                 error_printing("Missing operand for concatenation")

            current_fragment2=stack.pop()
            current_fragment1=stack.pop()
            current_fragment1.final.transition.append((None,current_fragment2.start))
            stack.append(Fragment(current_fragment1.start, current_fragment2.final))

        elif token=='|':
            if len(stack)<2:
                error_printing("Missing operand for |")

            current_fragment2=stack.pop()
            current_fragment1=stack.pop()
            s=NFA()
            f=NFA()
            s.transition.append((None, current_fragment1.start))
            s.transition.append((None,current_fragment2.start))
            current_fragment1.final.transition.append((None,f))
            current_fragment2.final.transition.append((None,f))

            stack.append(Fragment(s,f))

    if len(stack)!=1:
        error_printing("Malformed regex")


    fragment=stack.pop()
    fragment.final.isfinal=True

    return fragment.start, fragment.final
            
def  eps_closure(states):
    stack=list(states)
    closure=set(states)
    while stack:
        state=stack.pop()
        for char, next_t in state.transition:
            if char is None:
                if next_t not in closure:
                    closure.add(next_t)
                    stack.append(next_t)

    return tuple(sorted(closure, key=lambda s:s.nid))      

def convert_to_dfa(start_s, alphabet):
    s_closure= eps_closure({start_s})
    dfa_state={}
    not_process=[s_closure]
    dfa_state[s_closure]=0
    transitions=[]
    final_state=set()
    flag=0
    for s in s_closure:
        if s.isfinal:
            flag=1

    if flag:
        final_state.add(0)

    while not_process:
        current_closure=not_process.pop(0)
        id_current=dfa_state[current_closure]
        if id_current>=len(transitions):
            a=[]
            for i in range(id_current-len(transitions)+1):
                a+=[{}]
            transitions.extend(a)

        mapping_transition={}
        for c in alphabet:
            mset=set()
            for s in current_closure:
                for edge_c,next_t in s.transition:
                    if edge_c==c:
                        mset.add(next_t)
            if mset:
                closure=eps_closure(mset)
                if closure not in dfa_state:
                    dfa_state[closure]=len(dfa_state)
                    not_process.append(closure)
                    flag2=0
                    for s in closure:
                        if s.isfinal:
                            flag2=1
                
                    if flag2:
                        final_state.add(dfa_state[closure])

                mapping_transition[c]=dfa_state[closure]
        transitions[id_current]=mapping_transition

    return transitions,final_state,0    

debug_mode='--debug' in sys.argv
if debug_mode:
    sys.argv.remove('--debug')

regex=sys.stdin.readline().strip()

if regex:
    words=sys.stdin.read().split()
    tokens=preprocess_regex(regex)
    operators_s={'|','*','(',')','\1'}
    alphabet_c=set()

    for t in tokens:
        if t not in operators_s and t!='\0':
            alphabet_c.add(t)

    alphabets=sorted(list(alphabet_c))
    postfix_regex=convert_postfix(tokens)

    #print(postfix_regex)
    start_s, final_s =constructNFA(postfix_regex)

    transition,final_states,start_id=convert_to_dfa(start_s,alphabets)

    if debug_mode:
        header=["State"]+alphabets
        print(",".join(header), file=sys.stderr)

        for state_index in range(len(transition)):
            prefix=""
            is_start=(start_id==state_index)
            is_final=(state_index in final_states)

            if is_start and is_final:
                prefix="->*"
            elif is_start:
                prefix="->"
            elif is_final:
                prefix="*"

            row=[f"{prefix}{state_index}"]

            for c in alphabets:
                target=transition[state_index].get(c)
                if target is not None:
                    sttarget=str(target)
                    a=sttarget
                else:
                    a="-"
                row.append(a)

            print(",".join(row), file=sys.stderr)

    for w in words:
        current=start_id
        isfinal=True
        for c in w:
            if current<len(transition) and  c in transition[current]:
                current=transition[current][c]
            else:
                isfinal=False   
                break

        if isfinal and current in final_states:
            print(w)