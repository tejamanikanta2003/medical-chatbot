import heapq

# --- 1. Trie Implementation for Natural Language Matching ---

class TrieNode:
    """A node in the Trie data structure."""
    def __init__(self):
        # Dictionary to store children nodes
        self.children = {}
        # Stores a list of medical conditions/responses associated with a complete word
        self.responses = [] 

class Trie:
    """A Trie structure to store medical keywords and associated responses."""
    def __init__(self):
        self.root = TrieNode()

    def insert(self, keyword, response, priority):
        """Inserts a keyword and its response/priority into the Trie."""
        node = self.root
        for char in keyword:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        
        # Store the (response, priority) tuple at the end of the keyword
        node.responses.append({"response": response, "priority": priority})

    def search_responses(self, prefix):
        """
        Searches the Trie for all stored responses associated with a given prefix.
        This simulates fuzzy or prefix-based keyword matching.
        """
        node = self.root
        for char in prefix:
            if char in node.children:
                node = node.children[char]
            else:
                return [] # Prefix not found
        
        # Collects all responses from the current node and all descendant nodes
        results = []
        self._collect_all_responses(node, results)
        return results

    def _collect_all_responses(self, node, results):
        """Helper function to recursively collect all responses from a node downwards."""
        results.extend(node.responses)
        for child_node in node.children.values():
            self._collect_all_responses(child_node, results)

# --- 2. Priority Queue for Response Scheduling ---

class ResponseScheduler:
    """
    A Min-Heap Priority Queue to schedule chatbot responses.
    The response with the *highest priority score* will be extracted first.
    Since Python's heapq is a Min-Heap, we use *negative* priority scores
    to simulate a Max-Heap (e.g., -5 is smaller than -1).
    """
    def __init__(self):
        # Heap stores tuples: (-priority_score, response_text)
        self.heap = []
        
    def add_response(self, response_text, priority_score):
        """Adds a response to the queue with a priority."""
        # Use negative priority to make it a max-heap (highest priority_score comes first)
        heapq.heappush(self.heap, (-priority_score, response_text))

    def get_best_response(self):
        """Removes and returns the response with the highest priority."""
        if not self.is_empty():
            # Pop returns (-priority_score, response_text)
            # We return just the response_text
            neg_priority, response_text = heapq.heappop(self.heap)
            return response_text
        return "I'm sorry, I couldn't find a relevant response right now."

    def is_empty(self):
        """Checks if the scheduler is empty."""
        return len(self.heap) == 0

# --- 3. Medical Chatbot Logic Simulation ---

class MedicalChatbot:
    def __init__(self):
        self.knowledge_base = Trie()
        self.scheduler = ResponseScheduler()
        self._load_knowledge()

    def _load_knowledge(self):
        """Simulate loading medical knowledge into the Trie."""
        # Keyword, Response, Priority (1-5, 5 being highest urgency/relevance)
        self.knowledge_base.insert("fever", "A fever is a sign of infection. Check your temperature and consider an over-the-counter pain reliever.", 2)
        self.knowledge_base.insert("fev", "Did you mean fever? Please re-enter the full symptom.", 1)
        self.knowledge_base.insert("pain", "Where is the pain located? For general pain, rest and light stretching may help.", 3)
        self.knowledge_base.insert("chest pain", "CHEST PAIN can be a sign of a serious condition. Seek emergency medical attention IMMEDIATELY.", 5)
        self.knowledge_base.insert("sore throat", "A sore throat is common with colds. Try lozenges or warm tea.", 2)
        self.knowledge_base.insert("headache", "A common headache can be treated with rest. If severe, consult a doctor.", 3)
        self.knowledge_base.insert("severe headache", "A severe headache could indicate a migraine or other issue. Seek urgent care.", 4)
        
    def process_query(self, query):
        """Processes a user query using Trie and schedules responses by priority."""
        print(f"\n[USER]: {query}")
        
        # 1. Tokenize/Normalize (Simple simulation: lowercase and split)
        tokens = query.lower().split()
        
        # Clear the scheduler for the new query
        self.scheduler = ResponseScheduler()
        found_match = False
        
        # 2. Trie Matching: Find all relevant responses for each token
        for token in tokens:
            # Check for exact token match and prefix matches (e.g., 'che' matches 'chest pain')
            matches = self.knowledge_base.search_responses(token)
            
            for match in matches:
                # 3. Scheduling: Add potential responses to the Priority Queue
                self.scheduler.add_response(match["response"], match["priority"])
                found_match = True

        if not found_match:
            print("[CHATBOT: No Match] I am not trained to answer that. Please try a different medical query.")
            return

        # 4. Optimized Response: Extract the highest priority response
        best_response = self.scheduler.get_best_response()
        print(f"[CHATBOT: Optimized Response] {best_response}")
        
        # *Simulation of secondary responses based on remaining queue*
        while not self.scheduler.is_empty():
             secondary_response = self.scheduler.get_best_response()
             print(f"[CHATBOT: Secondary Suggestion] Consider this also: {secondary_response}")

# --- Sample Output Simulation ---

if __name__ == "__main__":
    chatbot = MedicalChatbot()

    # Query 1: High Urgency (Will be prioritized)
    chatbot.process_query("I am experiencing some chest pain and a little fever.")
    
    # Query 2: Low/Medium Urgency and Prefix Match
    chatbot.process_query("I have a bad headache")
    
    # Query 3: No Match
    chatbot.process_query("Tell me about my car.")