"""Module 1: Introduction to Data Structures and Complexity (19 topics)."""
from __future__ import annotations

from common import make_topic, write_module_topics

SEC_ID = "section-1"
SEC_TITLE = "Section 1: Foundations, Linear Structures & Algorithms"
MOD_ID = "module-1"
MOD_TITLE = "Module 1: Introduction to Data Structures and Complexity"


def m1(**kw):
    return make_topic(
        section_id=SEC_ID,
        section_title=SEC_TITLE,
        module_id=MOD_ID,
        module_title=MOD_TITLE,
        **kw,
    )


TOPICS = [
    m1(
        topic_number=1,
        syllabus_exact="Introduction to Data Structures.",
        topic_type="theory",
        difficulty="beginner",
        estimated_minutes=12,
        learning_objectives=[
            "Define what a data structure is in computer science.",
            "Distinguish between raw data, information, and organized storage.",
            "Identify how choosing a data structure shapes algorithm design.",
        ],
        tags=["data-structures", "foundations", "memory", "organization"],
        introduction="Every computer program stores and manipulates data. How that data is arranged in memory directly governs how fast a program runs and how much memory it consumes.",
        definition="A data structure is a specialized format for organizing, processing, retrieving, and storing data in a computer's memory so that specific operations can be performed efficiently.",
        detailed_explanation="Raw values such as integers, characters, or records become far more useful when placed inside a structure that captures their relationships. For example, storing 100,000 student IDs in an unsorted sequence forces a slow linear scan for each lookup, whereas placing them in a sorted array, balanced tree, or hash table turns the same lookup into milliseconds or microseconds. A data structure combines two aspects: the logical view (how elements relate conceptually) and the physical representation (how bytes are laid out in RAM or on disk).",
        intuitive_explanation="Think of a library with 10,000 books. Dumping them in one giant pile stores the same books as shelving them by genre and call number, yet finding a single title takes hours in the pile and seconds on the shelves. Data structures are those shelving systems for memory.",
        working_principle="Data structures define a storage layout (contiguous blocks, linked nodes, or indexed tables) paired with a contract of operations—typically insert, delete, search, traverse, and update—that preserve the layout's invariants.",
        terminology=[
            {"term": "Data", "meaning": "Raw, unorganized facts or values stored by a program."},
            {"term": "Information", "meaning": "Processed, contextualized data that carries meaning."},
            {"term": "Invariant", "meaning": "A structural property that must remain true before and after every operation."},
            {"term": "Logical vs Physical View", "meaning": "Conceptual organization seen by the programmer versus actual byte layout in memory."},
        ],
        examples=[
            {"title": "Contact Directory", "description": "Storing contacts in a hash map enables instant lookup by phone number; storing them in a sorted array enables alphabetical listing."},
            {"title": "Browser History", "description": "A stack naturally tracks visited pages so clicking Back returns the most recently visited URL."},
        ],
        complexity={
            "time_best": "Depends on chosen structure",
            "time_average": "Depends on chosen structure",
            "time_worst": "Depends on chosen structure",
            "space": "O(n) baseline for storing n elements plus structural overhead",
            "explanation": "A conceptual introduction does not define a single algorithm; each concrete structure trades space for faster access, insertion, or deletion.",
        },
        advantages=[
            "Improves efficiency of searching, sorting, and updates.",
            "Promotes reusable, modular software abstractions.",
            "Makes complex problems (routing, indexing, scheduling) tractable at scale.",
        ],
        disadvantages=[
            "Advanced structures introduce implementation complexity and pointer/metadata overhead.",
            "Choosing the wrong structure can degrade performance severely on real workloads.",
        ],
        applications=[
            "Operating system scheduling queues and file system trees.",
            "Database B-trees and hash indexes.",
            "Compilers using stacks, symbol tables, and syntax trees.",
        ],
        common_mistakes=[
            "Treating data structures as isolated language syntax instead of memory-organization strategies.",
            "Ignoring the dominant operation (read-heavy vs write-heavy) when picking a structure.",
        ],
        faqs=[
            {"q": "Are data structures tied to one programming language?", "a": "No. They are language-independent concepts implemented differently in C, C++, Java, Python, and other languages."},
            {"q": "What is the relationship between data structures and algorithms?", "a": "As Niklaus Wirth famously wrote, Programs = Algorithms + Data Structures. Algorithms manipulate the organization provided by data structures."},
        ],
        revision_summary=[
            "A data structure organizes data for efficient access and modification.",
            "Every structure has a logical model, a physical memory layout, and core operations.",
            "Selecting the right structure depends on workload patterns and memory constraints.",
        ],
    ),
    m1(
        topic_number=2,
        syllabus_exact="Abstract Data Types (ADT).",
        topic_type="theory",
        difficulty="beginner",
        estimated_minutes=12,
        learning_objectives=[
            "Explain the difference between an Abstract Data Type and its concrete implementation.",
            "Specify operations, preconditions, and postconditions for common ADTs.",
        ],
        tags=["adt", "abstraction", "encapsulation", "interfaces"],
        prerequisites=["sec1-mod1-t01-introduction-to-data-structures"],
        introduction="When you use a stack or a queue, you usually care about what operations it supports—not whether it is backed by an array or a linked list. That separation of contract from implementation is the Abstract Data Type (ADT).",
        definition="An Abstract Data Type (ADT) is a mathematical or logical specification of a data type defined strictly by its behavior (the values it can hold and the operations permitted on them), independent of how it is implemented in memory.",
        detailed_explanation="An ADT acts as an interface boundary. For instance, the List ADT declares operations like `get(i)`, `insert(i, x)`, `remove(i)`, and `size()`. Beneath that interface, one implementation might use a dynamic array (giving O(1) random access) while another uses a doubly linked list (giving O(1) insertion at a known node). Because client code interacts only with the ADT contract, you can swap implementations without rewriting calling logic.",
        intuitive_explanation="Think of a car's steering wheel and pedals. Every driver uses the same interface (accelerate, brake, steer) regardless of whether the engine is electric, hybrid, or gasoline. An ADT is that driving interface for data.",
        working_principle="An ADT specifies: (1) the domain of values, (2) operation signatures, and (3) behavioral axioms/constraints (such as LIFO for a Stack ADT). Concrete data structures implement those operations using actual variables, arrays, or pointers.",
        terminology=[
            {"term": "Encapsulation", "meaning": "Hiding internal representation details behind a public interface."},
            {"term": "Precondition", "meaning": "A condition that must hold before calling an operation (e.g., stack must be non-empty before pop)."},
            {"term": "Postcondition", "meaning": "A guarantee that holds after the operation finishes successfully."},
            {"term": "Implementation Independence", "meaning": "Changing internal storage does not break code that relies only on the ADT contract."},
        ],
        examples=[
            {"title": "Stack ADT", "description": "Operations: push(x), pop(), peek(), isEmpty(). Can be implemented with either an array or a singly linked list."},
            {"title": "Queue ADT", "description": "Operations: enqueue(x), dequeue(), front(), isEmpty(). Can use a circular array or linked list with head/tail pointers."},
        ],
        complexity={
            "time_best": "Implementation-dependent",
            "time_average": "Implementation-dependent",
            "time_worst": "Implementation-dependent",
            "space": "Implementation-dependent",
            "explanation": "An ADT defines behavior, not runtime cost. Concrete backing structures determine Big-O complexity.",
        },
        advantages=[
            "Reduces complexity via abstraction and clean modularity.",
            "Allows swapping backing data structures to optimize performance later.",
            "Simplifies unit testing against a well-defined contract.",
        ],
        disadvantages=[
            "Indirection through interfaces can add slight runtime overhead in low-level systems.",
            "Hiding cost differences can mislead developers who assume all implementations perform identically.",
        ],
        applications=[
            "Java Collections Framework (`List`, `Set`, `Map`, `Queue` interfaces).",
            "C++ Standard Template Library containers and Python abstract base classes.",
            "Designing modular APIs in large-scale software engineering.",
        ],
        common_mistakes=[
            "Confusing an ADT (the specification, e.g., Map) with a concrete structure (e.g., HashMap or TreeMap).",
            "Forgetting to document error conditions like underflow or missing keys.",
        ],
        faqs=[
            {"q": "Is a class always an ADT?", "a": "Not always. A class becomes a concrete implementation of an ADT when it encapsulates private fields and exposes only the ADT's public operations."},
        ],
        revision_summary=[
            "ADTs describe WHAT operations exist and their rules, not HOW they are coded.",
            "Common ADTs include List, Stack, Queue, Deque, Priority Queue, Set, and Map.",
            "Data structures provide concrete memory layouts that implement ADTs.",
        ],
    ),
    m1(
        topic_number=3,
        syllabus_exact="Need and importance of data structures.",
        topic_type="theory",
        difficulty="beginner",
        estimated_minutes=10,
        learning_objectives=[
            "Explain why modern software cannot rely solely on primitive variables.",
            "Connect data structure choice to scalability, latency, and memory footprint.",
        ],
        tags=["foundations", "scalability", "efficiency"],
        prerequisites=["sec1-mod1-t01-introduction-to-data-structures"],
        introduction="On a 10-item input, almost any code feels instant. On 10 million items, the right data structure finishes in a fraction of a second while a naive one can stall for hours.",
        definition="The need for data structures arises from the requirement to process large, growing, and interconnected datasets efficiently within finite CPU time and memory limits.",
        detailed_explanation="Four core engineering pressures drive the study of data structures: (1) Processor speed—CPUs cannot brute-force billions of unindexed records per second; (2) Data search—indexed structures like binary search trees and hash tables cut search time dramatically; (3) Multiple requests—web servers handle thousands of concurrent requests using queues, caches, and locks; (4) Reusability and maintainability—well-structured abstractions prevent ad-hoc spaghetti code.",
        intuitive_explanation="If you need to hand a letter to one friend, keeping addresses in your head works. Running a national postal service requires zip codes, sorting hubs, and delivery routes—all forms of data structuring.",
        working_principle="By imposing predictable organization on data (sorted order, hashing, hierarchy, or linkage), programs eliminate redundant work during lookup, insertion, deletion, and aggregation.",
        terminology=[
            {"term": "Scalability", "meaning": "The ability of a system to maintain acceptable performance as input size grows."},
            {"term": "Bottleneck", "meaning": "The slowest component that limits overall system throughput."},
            {"term": "Reusability", "meaning": "Applying well-tested structures across multiple programs and domains."},
        ],
        examples=[
            {"title": "Linear vs Binary Search on 1,000,000 records", "description": "Linear scan checks up to 1,000,000 items; binary search on a sorted array needs at most 20 comparisons."},
            {"title": "E-commerce Product Search", "description": "Inverted indexes and tries power instant autocomplete and keyword retrieval across millions of SKUs."},
        ],
        complexity={
            "time_best": "O(1) achievable with direct/hash structures",
            "time_average": "O(log n) to O(n) depending on structure",
            "time_worst": "Prevents unnecessary O(n²) blowups",
            "space": "Balanced against latency requirements",
            "explanation": "Better organization trades modest structural memory for dramatic reductions in operation count.",
        },
        advantages=[
            "Enables real-time responsiveness on massive datasets.",
            "Optimizes memory usage through compact representations (e.g., sparse matrices).",
            "Provides standardized solutions to recurring software problems.",
        ],
        disadvantages=[
            "Requires upfront design effort to analyze access patterns.",
            "Over-engineering simple problems with complex structures wastes development time.",
        ],
        applications=[
            "Search engines, social networks, GPS navigation, banking ledgers, and AI/ML pipelines.",
        ],
        common_mistakes=[
            "Prematurely optimizing tiny datasets with overly complicated structures.",
            "Assuming faster hardware removes the need for good data structures.",
        ],
        faqs=[
            {"q": "Why can't faster CPUs replace data structures?", "a": "Because algorithmic growth rates (e.g., O(n²) vs O(n log n)) quickly outpace any constant-factor hardware speedup as n grows."},
        ],
        revision_summary=[
            "Data structures address speed, memory efficiency, concurrent access, and scalability.",
            "Good organization drastically lowers comparison and movement counts.",
            "Hardware speedups never beat asymptotic improvements at large scale.",
        ],
    ),
    m1(
        topic_number=4,
        syllabus_exact="Classification of data structures.",
        topic_type="theory",
        difficulty="beginner",
        estimated_minutes=12,
        learning_objectives=[
            "Classify data structures into primitive vs non-primitive categories.",
            "Subdivide non-primitive structures into linear and non-linear families.",
        ],
        tags=["classification", "primitive", "non-primitive", "taxonomy"],
        prerequisites=["sec1-mod1-t01-introduction-to-data-structures"],
        introduction="Data structures form a clean taxonomy that helps you map a problem's shape directly to the right family of tools.",
        definition="Data structures are broadly classified into Primitive (built-in atomic types) and Non-Primitive (derived structures that organize collections of elements), which further split into Linear and Non-Linear structures.",
        detailed_explanation="Primitive types—integers, floating-point numbers, characters, booleans, and pointers—are directly supported by machine instructions. Non-primitive structures combine primitives to represent richer collections. Linear structures (arrays, linked lists, stacks, queues) arrange items sequentially so every element except the ends has a unique predecessor and successor. Non-linear structures (trees, heaps, graphs) capture hierarchical or arbitrary many-to-many relationships. Structures can also be categorized orthogonally as static vs dynamic, and homogeneous vs heterogeneous.",
        intuitive_explanation="Think of Lego bricks: primitive types are single bricks, linear structures are single-file chains of bricks, and non-linear structures are branching castles or road networks.",
        working_principle="Each class exposes a different connectivity topology between elements, determining how traversals, insertions, and lookups operate.",
        terminology=[
            {"term": "Primitive Data Structure", "meaning": "Basic built-in types storing a single value (int, float, char, bool)."},
            {"term": "Non-Primitive Data Structure", "meaning": "Composite structures storing collections of values in structured relationships."},
            {"term": "Homogeneous", "meaning": "All elements have the same data type (e.g., an integer array)."},
            {"term": "Heterogeneous", "meaning": "Elements can have different data types (e.g., a struct or object record)."},
        ],
        examples=[
            {"title": "Linear Family", "description": "Array, Singly/Doubly/Circular Linked List, Stack, Queue, Deque."},
            {"title": "Non-Linear Family", "description": "Binary Tree, BST, AVL Tree, Heap, Graph."},
        ],
        complexity={
            "time_best": "Varies by family",
            "time_average": "Linear traversal is O(n); trees often support O(log n)",
            "time_worst": "Varies by family",
            "space": "O(n) for standard collections; O(V+E) or O(V²) for graphs",
            "explanation": "Classification organizes structures by relationship topology, not a single time bound.",
        },
        advantages=[
            "Provides a mental map for choosing structures systematically.",
            "Highlights shared trade-offs within each family.",
        ],
        disadvantages=[
            "Hybrid structures (like hash tables using linked lists or adjacency lists) span multiple categories.",
        ],
        applications=[
            "System design interviews, CS curriculum progression, and software architecture reviews.",
        ],
        common_mistakes=[
            "Classifying a 2D matrix as non-linear when logically it is typically stored as a linear contiguous block or array of arrays.",
            "Forgetting that hash tables are associative structures often built from arrays plus linked lists.",
        ],
        faqs=[
            {"q": "Is a string primitive or non-primitive?", "a": "Conceptually a sequence of characters (linear non-primitive structure), though some languages treat it as a built-in value type."},
        ],
        revision_summary=[
            "Primitive: int, float, char, boolean, pointer.",
            "Non-Primitive → Linear (Array, Linked List, Stack, Queue) and Non-Linear (Tree, Graph).",
            "Orthogonal axes include static vs dynamic and homogeneous vs heterogeneous.",
        ],
    ),
    m1(
        topic_number=5,
        syllabus_exact="Linear and non-linear data structures.",
        topic_type="comparison",
        difficulty="beginner",
        estimated_minutes=12,
        learning_objectives=[
            "Compare linear and non-linear structures across organization, traversal, and memory usage.",
            "Select the appropriate category for sequential vs hierarchical/networked problems.",
        ],
        tags=["linear", "non-linear", "comparison"],
        prerequisites=["sec1-mod1-t04-classification-of-data-structures"],
        introduction="The single most important structural distinction in DSA is whether elements sit in a single sequence or branch into multiple paths.",
        definition="In linear data structures, elements are arranged sequentially on a single level with at most one predecessor and one successor. In non-linear data structures, elements can connect to multiple elements across hierarchies or networks.",
        detailed_explanation="Linear structures (arrays, linked lists, stacks, queues) are traversed in a single run from start to end and are simple to implement and reason about. However, they struggle to represent hierarchical data (like folder systems) or networked relationships (like friendships or road maps). Non-linear structures (trees, heaps, graphs) mirror those natural relationships directly and often enable logarithmic search and priority operations at the cost of trickier pointer management and traversal algorithms (recursion, BFS, DFS).",
        intuitive_explanation="A train with linked carriages is linear—you walk straight from car 1 to car 5. A family tree or a city subway map is non-linear—each station or person can connect to several others.",
        working_principle="Linear structures preserve a 1D order index or next-pointer chain. Non-linear structures maintain parent/child pointers, left/right links, or adjacency matrices/lists.",
        terminology=[
            {"term": "Single-level", "meaning": "All elements conceptually lie along one sequential axis."},
            {"term": "Multi-level / Hierarchical", "meaning": "Elements form parent-child levels such as root, internal nodes, and leaves."},
            {"term": "Traversal", "meaning": "Visiting every element systematically (single pass vs recursive/graph traversal)."},
        ],
        examples=[
            {"title": "Linear Example", "description": "Print job queue where documents print sequentially in arrival order."},
            {"title": "Non-Linear Example", "description": "File system directory tree where one folder contains many subfolders and files."},
        ],
        complexity={
            "time_best": "O(1) access/update at known position",
            "time_average": "O(n) linear traversal; O(log n) search in balanced trees",
            "time_worst": "O(n) for linear & unbalanced trees; O(V+E) for graph traversal",
            "space": "O(n) typically; non-linear structures add extra link/edge storage",
            "explanation": "Branching allows balanced trees to eliminate half the search space per step, achieving logarithmic height.",
        },
        advantages=[
            "Linear: simple implementation, cache-friendly (for arrays), single-pass traversal.",
            "Non-linear: naturally models hierarchies/networks, enables O(log n) balanced search.",
        ],
        disadvantages=[
            "Linear: poor fit for multi-branch relationships; linear search on unsorted data.",
            "Non-linear: higher pointer overhead, more complex invariants and algorithms.",
        ],
        applications=[
            "Linear: undo buffers, CPU task queues, logs, streaming buffers.",
            "Non-linear: DOM trees, database indexes, social graphs, GPS shortest-path routing.",
        ],
        common_mistakes=[
            "Assuming non-linear structures always use more time than linear ones.",
            "Ignoring that trees are actually a restricted acyclic subset of graphs.",
        ],
        faqs=[
            {"q": "Can a non-linear structure be stored in a linear array?", "a": "Yes! Binary heaps and complete binary trees are stored compactly in 1D arrays using index arithmetic (2i+1 and 2i+2)."},
        ],
        revision_summary=[
            "Linear = sequential, single-level, one-pass traversal.",
            "Non-linear = hierarchical/networked, multi-level, branching traversal.",
            "Choose based on whether your problem is a sequence, hierarchy, or network.",
        ],
    ),
    m1(
        topic_number=6,
        syllabus_exact="Static and dynamic data structures.",
        topic_type="comparison",
        difficulty="beginner",
        estimated_minutes=12,
        learning_objectives=[
            "Differentiate compile-time fixed sizing from runtime dynamic allocation.",
            "Evaluate memory overhead, resizing costs, and fragmentation risks.",
        ],
        tags=["static", "dynamic", "memory-allocation"],
        prerequisites=["sec1-mod1-t04-classification-of-data-structures"],
        introduction="Before allocating memory, a program must decide whether the structure's capacity is fixed up front or allowed to grow and shrink as data arrives.",
        definition="Static data structures have a fixed memory size allocated at compile time or before execution begins. Dynamic data structures allocate and release memory at runtime so their size can expand or contract as needed.",
        detailed_explanation="A classic C array like `int scores[100];` is static: its capacity cannot change while the program runs. If only 10 scores arrive, 90 slots sit wasted; if 101 scores arrive, it overflows. By contrast, a linked list or a resizable dynamic array (`std::vector`, Python `list`, Java `ArrayList`) allocates heap memory dynamically. Dynamic allocation eliminates rigid limits and reduces waste for unpredictable inputs, but introduces heap-allocation overhead, pointer storage (for linked nodes), or occasional resizing copies (for dynamic arrays).",
        intuitive_explanation="A static structure is like a fixed-size egg carton holding 12 eggs. A dynamic structure is like a modular bento box where you snap on extra compartments whenever you buy more food.",
        working_principle="Static memory usually resides on the stack or data segment in contiguous addresses. Dynamic memory is requested from the heap (`malloc`/`new`) and explicitly freed (`free`/`delete`) or reclaimed by a garbage collector.",
        terminology=[
            {"term": "Stack Memory", "meaning": "Fast, automatically managed LIFO region used for fixed-size local variables and call frames."},
            {"term": "Heap Memory", "meaning": "Flexible runtime memory pool used for dynamic allocations."},
            {"term": "Overflow", "meaning": "Attempting to insert into a full static structure."},
            {"term": "Fragmentation", "meaning": "Scattered small gaps of unused memory caused by repeated dynamic allocations and frees."},
        ],
        examples=[
            {"title": "Static", "description": "Days of the week array (`size = 7`), fixed-size ring buffer in an embedded sensor."},
            {"title": "Dynamic", "description": "Linked list of active network connections, dynamically growing chat message log."},
        ],
        complexity={
            "time_best": "O(1) access in static arrays",
            "time_average": "O(1) amortized append in dynamic arrays; O(1) head insert in linked lists",
            "time_worst": "O(n) resize copy when a dynamic array doubles",
            "space": "Static may waste unused capacity; dynamic adds pointer/allocator metadata",
            "explanation": "Dynamic sizing saves wasted slots when input size is unknown, while static sizing avoids pointer overhead and heap latency.",
        },
        advantages=[
            "Static: predictable footprint, fast stack allocation, zero pointer overhead, great cache locality.",
            "Dynamic: flexible capacity, handles unknown input sizes gracefully, no rigid compile-time ceiling.",
        ],
        disadvantages=[
            "Static: risk of overflow or under-utilization.",
            "Dynamic: slower heap allocation, potential memory leaks (in C/C++), and fragmentation.",
        ],
        applications=[
            "Static: embedded firmware, lookup tables, real-time audio buffers.",
            "Dynamic: web applications, databases, editors, dynamic graphs.",
        ],
        common_mistakes=[
            "Forgetting to `free()` or `delete` heap-allocated memory in C/C++, causing memory leaks.",
            "Confusing static memory size with immutability of values (elements inside a static array can still be modified).",
        ],
        faqs=[
            {"q": "Is a dynamic array (vector/ArrayList) static or dynamic?", "a": "It is a dynamic data structure backed internally by a contiguous array that reallocates and copies elements when capacity is exceeded."},
        ],
        revision_summary=[
            "Static = fixed size, contiguous, fast access, risk of overflow or waste.",
            "Dynamic = runtime resizing on heap, flexible, slight overhead for pointers/allocation.",
        ],
    ),
    m1(
        topic_number=7,
        syllabus_exact="Introduction to algorithms.",
        topic_type="theory",
        difficulty="beginner",
        estimated_minutes=12,
        learning_objectives=[
            "Define an algorithm and list its five classic properties.",
            "Distinguish between an algorithm, pseudocode, and a program.",
        ],
        tags=["algorithms", "foundations", "problem-solving"],
        introduction="A data structure stores data nicely; an algorithm is the exact recipe that turns that stored data into an answer.",
        definition="An algorithm is a finite, well-defined sequence of unambiguous instructions that takes zero or more inputs and produces at least one output to solve a specific computational problem.",
        detailed_explanation="Donald Knuth highlights five essential characteristics of every valid algorithm: (1) Input—zero or more externally supplied values; (2) Output—at least one produced result; (3) Definiteness—each step is clear and unambiguous; (4) Finiteness—it must terminate after a finite number of steps; (5) Effectiveness—every step is basic enough to be executed in finite time. An algorithm is language-agnostic; pseudocode expresses its logic cleanly before coding it in C, C++, Java, or Python.",
        intuitive_explanation="Think of a cooking recipe. If it tells you to 'bake until done' without defining done, it lacks definiteness. If it loops forever stirring, it lacks finiteness. A great algorithm leaves zero guesswork.",
        working_principle="An algorithm breaks a problem into deterministic state transitions starting from the initial input and terminating at a state satisfying the problem's output specification.",
        terminology=[
            {"term": "Finiteness", "meaning": "Guarantee that execution terminates on every valid input."},
            {"term": "Definiteness", "meaning": "Absence of ambiguous instructions."},
            {"term": "Effectiveness", "meaning": "Each operation is simple and executable in practice."},
            {"term": "Pseudocode", "meaning": "Structured, human-readable notation for expressing algorithmic logic without strict compiler syntax."},
        ],
        pseudocode="ALGORITHM FindMax(A[0..n-1])\n  if n == 0 then return ERROR\n  maxVal <- A[0]\n  for i <- 1 to n - 1 do\n    if A[i] > maxVal then\n      maxVal <- A[i]\n  return maxVal",
        examples=[
            {"title": "Finding the Maximum", "description": "Scan the array once while tracking the largest element seen so far."},
            {"title": "Euclid's GCD Algorithm", "description": "Repeatedly replace (a, b) with (b, a mod b) until b is 0."},
        ],
        dry_run=[
            "Input A = [12, 4, 29, 7], n = 4.",
            "Initialize maxVal = 12.",
            "i = 1: A[1] = 4 is not > 12 → maxVal stays 12.",
            "i = 2: A[2] = 29 > 12 → maxVal becomes 29.",
            "i = 3: A[3] = 7 is not > 29 → maxVal stays 29.",
            "Return 29.",
        ],
        code={
            "c": '#include <stdio.h>\nint find_max(const int a[], int n) {\n    int max_val = a[0];\n    for (int i = 1; i < n; i++) {\n        if (a[i] > max_val) max_val = a[i];\n    }\n    return max_val;\n}\nint main(void) {\n    int a[] = {12, 4, 29, 7};\n    printf("%d\\n", find_max(a, 4));\n    return 0;\n}',
            "cpp": '#include <iostream>\n#include <vector>\nint findMax(const std::vector<int>& a) {\n    int maxVal = a[0];\n    for (size_t i = 1; i < a.size(); ++i)\n        if (a[i] > maxVal) maxVal = a[i];\n    return maxVal;\n}\nint main() {\n    std::vector<int> a = {12, 4, 29, 7};\n    std::cout << findMax(a) << "\\n";\n}',
            "java": 'public class FindMax {\n    public static int findMax(int[] a) {\n        int maxVal = a[0];\n        for (int i = 1; i < a.length; i++) {\n            if (a[i] > maxVal) maxVal = a[i];\n        }\n        return maxVal;\n    }\n    public static void main(String[] args) {\n        int[] a = {12, 4, 29, 7};\n        System.out.println(findMax(a));\n    }\n}',
            "python": 'def find_max(arr):\n    if not arr:\n        raise ValueError("Array must not be empty")\n    max_val = arr[0]\n    for x in arr[1:]:\n        if x > max_val:\n            max_val = x\n    return max_val\n\nif __name__ == "__main__":\n    print(find_max([12, 4, 29, 7]))',
        },
        complexity={
            "time_best": "O(n)",
            "time_average": "O(n)",
            "time_worst": "O(n)",
            "space": "O(1)",
            "explanation": "FindMax inspects every element of the unsorted array exactly once using a single tracking variable.",
        },
        advantages=[
            "Independent of programming language and hardware.",
            "Enables correctness verification and complexity analysis before coding.",
        ],
        disadvantages=[
            "Correct logic alone does not guarantee optimal performance without analysis.",
        ],
        applications=[
            "Every automated computation—from sorting and cryptography to recommendation engines.",
        ],
        common_mistakes=[
            "Forgetting edge cases such as empty input or single-element arrays.",
            "Writing loops whose termination condition may never become true.",
        ],
        faqs=[
            {"q": "How is an algorithm different from a program?", "a": "An algorithm is the abstract step-by-step design; a program is its concrete implementation written in a programming language."},
        ],
        revision_summary=[
            "Algorithms require Input, Output, Definiteness, Finiteness, and Effectiveness.",
            "One problem can have many valid algorithms with very different efficiencies.",
        ],
    ),
    m1(
        topic_number=8,
        syllabus_exact="Algorithm analysis.",
        topic_type="theory",
        difficulty="beginner",
        estimated_minutes=12,
        learning_objectives=[
            "Contrast a priori (theoretical) analysis with a posteriori (empirical) benchmarking.",
            "Understand why we measure operation growth as a function of input size n.",
        ],
        tags=["analysis", "a-priori", "a-posteriori", "benchmarking"],
        prerequisites=["sec1-mod1-t07-introduction-to-algorithms"],
        introduction="Two algorithms may both produce the exact right answer, yet one handles millions of users while the other crashes under load. Algorithm analysis lets us compare them rigorously.",
        definition="Algorithm analysis is the systematic evaluation of the computational resources—primarily time and memory—required by an algorithm as a function of input size n.",
        detailed_explanation="There are two complementary approaches. A priori analysis is performed theoretically before running code: it counts primitive operations as a function of input size n, independent of CPU speed, compiler flags, or OS background load. A posteriori analysis executes the implemented program on real hardware and records elapsed time and peak memory. In DSA, we rely on a priori analysis to compare asymptotic scalability, then use a posteriori benchmarks to tune real-world constant factors and cache behavior.",
        intuitive_explanation="A priori analysis is like reading a car's aerodynamic specs and engine torque curve before buying. A posteriori analysis is taking it for a test drive on a real highway.",
        working_principle="Count how many times dominant operations execute relative to input size n (e.g., loop iterations, comparisons, recursive calls), then simplify to the leading growth term.",
        terminology=[
            {"term": "A Priori Analysis", "meaning": "Theoretical, hardware-independent growth analysis done using math."},
            {"term": "A Posteriori Analysis", "meaning": "Empirical runtime and memory measurement on an actual machine."},
            {"term": "Input Size (n)", "meaning": "Measure of how large the input is (number of elements, vertices, bits)."},
            {"term": "Asymptotic Behavior", "meaning": "How resource usage grows as n tends toward infinity."},
        ],
        examples=[
            {"title": "Operation Counting", "description": "A single loop from 0 to n-1 performs n iterations; a nested loop of n × n performs n² iterations."},
        ],
        complexity={
            "time_best": "Depends on algorithm under analysis",
            "time_average": "Depends on algorithm under analysis",
            "time_worst": "Depends on algorithm under analysis",
            "space": "Count auxiliary variables, stacks, and buffers",
            "explanation": "Analysis measures growth rate rather than raw clock milliseconds.",
        },
        advantages=[
            "Fairly compares algorithms independent of CPU, RAM, or language speed.",
            "Predicts performance bottlenecks before deploying at scale.",
        ],
        disadvantages=[
            "Asymptotic bounds hide constant factors that matter when n is very small.",
        ],
        applications=[
            "Choosing between Merge Sort, Quick Sort, and Insertion Sort; capacity planning.",
        ],
        common_mistakes=[
            "Measuring only wall-clock time on tiny inputs and assuming the result generalizes to large n.",
        ],
        faqs=[
            {"q": "Why do we drop constant factors like 3 in 3n + 5?", "a": "As n becomes very large, growth shape (linear vs quadratic) dominates any fixed multiplier."},
        ],
        revision_summary=[
            "A priori = theoretical, machine-independent; A posteriori = empirical benchmarking.",
            "Always express resource cost as a function of input size n.",
        ],
    ),
    m1(
        topic_number=9,
        syllabus_exact="Time complexity.",
        topic_type="theory",
        difficulty="beginner",
        estimated_minutes=15,
        learning_objectives=[
            "Derive time complexity expressions for sequential, looping, and logarithmic algorithms.",
            "Rank standard complexity classes from O(1) to O(2^n).",
        ],
        tags=["time-complexity", "growth-rate", "big-o"],
        prerequisites=["sec1-mod1-t08-algorithm-analysis"],
        introduction="Time complexity does not measure seconds on a stopwatch—it measures how the number of basic operations grows when your input doubles or multiplies by ten.",
        definition="Time complexity is a function T(n) describing the number of elementary operations an algorithm performs in relation to the size n of its input.",
        detailed_explanation="Common growth rates ranked from fastest to slowest: O(1) constant (array index access), O(log n) logarithmic (binary search), O(n) linear (single loop), O(n log n) linearithmic (merge sort), O(n²) quadratic (nested loops), O(2^n) exponential (naive recursive Fibonacci), and O(n!) factorial (brute-force permutations). Doubling n keeps O(1) flat, adds 1 step for O(log n), doubles work for O(n), and quadruples work for O(n²).",
        intuitive_explanation="Imagine finding a word in a dictionary. Reading page by page is O(n). Opening to the middle and discarding half each time is O(log n). Checking every pair of words against each other is O(n²).",
        working_principle="Sum the step costs of sequential blocks (take the maximum dominant term), multiply nested loop counts, and solve recurrence relations (e.g., T(n) = 2T(n/2) + n) for recursive algorithms.",
        terminology=[
            {"term": "Elementary Operation", "meaning": "A step taking constant time such as comparison, addition, or assignment."},
            {"term": "Dominant Term", "meaning": "The fastest-growing term as n → ∞ (e.g., n² dominates 5n + 20)."},
            {"term": "Logarithmic Growth", "meaning": "Input size shrinks by a constant factor (typically 2) at every step."},
        ],
        examples=[
            {"title": "Sum 1 to n (Loop)", "description": "for i in 1..n: total += i → O(n) time."},
            {"title": "Sum 1 to n (Formula)", "description": "n * (n + 1) / 2 → O(1) time regardless of how huge n is."},
        ],
        complexity={
            "time_best": "O(1) ideal class",
            "time_average": "Class-dependent (O(log n), O(n), O(n log n), ...)",
            "time_worst": "O(2^n) or O(n!) for brute-force search",
            "space": "Analyzed separately as space complexity",
            "explanation": "Time complexity expresses operation count scaling, not CPU clock speed.",
        },
        advantages=[
            "Instantly highlights algorithms that will fail on large inputs.",
            "Guides optimization toward the highest-impact loops or recursions.",
        ],
        disadvantages=[
            "Does not account for cache misses, branch prediction, or disk I/O overhead directly.",
        ],
        applications=[
            "Evaluating sorting, searching, graph algorithms, and database query plans.",
        ],
        common_mistakes=[
            "Thinking every nested loop is O(n²)—if the inner loop runs a constant 5 times, it is O(n).",
            "Assuming two sequential loops of size n give O(n²); they add to O(2n) = O(n).",
        ],
        faqs=[
            {"q": "What base is log in O(log n)?", "a": "Usually base 2 in CS, though any constant base differs only by a constant factor and is ignored in asymptotic notation."},
        ],
        revision_summary=[
            "Growth order: O(1) < O(log n) < O(n) < O(n log n) < O(n²) < O(2^n) < O(n!).",
            "Sequential steps add (keep dominant); nested steps multiply.",
        ],
    ),
    m1(
        topic_number=10,
        syllabus_exact="Space complexity.",
        topic_type="theory",
        difficulty="beginner",
        estimated_minutes=12,
        learning_objectives=[
            "Distinguish total space complexity from auxiliary space.",
            "Account for recursion call-stack frames when computing space.",
        ],
        tags=["space-complexity", "auxiliary-space", "memory"],
        prerequisites=["sec1-mod1-t08-algorithm-analysis"],
        introduction="Fast algorithms are useless if they exhaust available RAM. Space complexity tells us how memory usage grows with input size.",
        definition="Space complexity measures the total memory an algorithm requires as a function of input size n, comprising both input space and auxiliary (extra working) space.",
        detailed_explanation="Total Space = Input Space + Auxiliary Space. Because every algorithm must hold its input, engineers focus on auxiliary space—the extra arrays, hash tables, pointers, and call-stack frames allocated during execution. An in-place algorithm like Insertion Sort uses O(1) auxiliary space. Merge Sort allocates temporary subarrays during merging, using O(n) auxiliary space. Recursive algorithms consume O(d) call-stack space, where d is the maximum recursion depth.",
        intuitive_explanation="Think of sorting a deck of cards. Rearranging cards right on the table uses O(1) extra space (in-place). Buying a second table to lay out sorted piles uses O(n) auxiliary space.",
        working_principle="Add the memory of scalar variables (O(1)), dynamic buffers allocated relative to n, and peak simultaneous stack frames during recursion.",
        terminology=[
            {"term": "Auxiliary Space", "meaning": "Extra temporary memory required by the algorithm beyond the input itself."},
            {"term": "In-Place Algorithm", "meaning": "An algorithm using O(1) or O(log n) auxiliary space."},
            {"term": "Call Stack Space", "meaning": "Memory occupied by active function frames during recursive calls."},
        ],
        examples=[
            {"title": "Iterative Reverse Array", "description": "Swaps elements using left/right indices → O(1) auxiliary space."},
            {"title": "Creating a Duplicate Array", "description": "Copies all n elements into a new array → O(n) auxiliary space."},
        ],
        complexity={
            "time_best": "N/A (memory metric)",
            "time_average": "N/A (memory metric)",
            "time_worst": "N/A (memory metric)",
            "space": "O(1) constant to O(n²) matrix/DP table",
            "explanation": "Space complexity tracks peak memory simultaneously alive—sequentially freed buffers do not always stack up.",
        },
        advantages=[
            "Prevents out-of-memory crashes and stack overflow errors.",
            "Highlights memory-saving in-place techniques for embedded systems.",
        ],
        disadvantages=[
            "Minimizing space aggressively can sometimes slow down time complexity.",
        ],
        applications=[
            "Mobile/embedded programming, big-data streaming, and recursion depth safety checks.",
        ],
        common_mistakes=[
            "Forgetting the hidden O(n) or O(log n) call stack cost of recursive functions.",
            "Confusing total space (includes input) with auxiliary space (extra memory only).",
        ],
        faqs=[
            {"q": "If a function allocates and frees an array inside a loop, is space O(n) or O(n²)?", "a": "Peak memory alive at any moment is O(n), assuming the previous allocation is freed before the next."},
        ],
        revision_summary=[
            "Auxiliary space excludes the input itself and measures extra working memory.",
            "Recursive algorithms always consume stack space proportional to max depth.",
            "In-place algorithms keep extra memory minimal (O(1)).",
        ],
    ),
    m1(
        topic_number=11,
        syllabus_exact="Big-O notation.",
        topic_type="theory",
        difficulty="beginner",
        estimated_minutes=14,
        learning_objectives=[
            "State the formal mathematical definition of Big-O notation.",
            "Identify upper bounds correctly and simplify polynomial expressions.",
        ],
        tags=["big-o", "asymptotic", "upper-bound"],
        prerequisites=["sec1-mod1-t09-time-complexity"],
        introduction="Big-O is the universal vocabulary engineers use to guarantee an algorithm's growth will never exceed a specified ceiling.",
        definition="A function f(n) is O(g(n)) if there exist positive constants c and n₀ such that 0 ≤ f(n) ≤ c · g(n) for all n ≥ n₀.",
        detailed_explanation="Big-O represents an asymptotic upper bound. Saying Linear Search is O(n) means that beyond some threshold size n₀, its step count will never grow faster than a constant multiple of n. Technically, O(n) is also O(n²) because n ≤ n², though in practice we always report the tightest useful upper bound. To simplify f(n) to Big-O: keep only the highest-order term and drop its constant coefficient (e.g., 4n² + 7n + 100 becomes O(n²)).",
        intuitive_explanation="Think of Big-O as a speed limit sign: 'I guarantee this algorithm will not grow faster than this curve as inputs get huge.'",
        working_principle="Find constants c > 0 and n₀ ≥ 1 satisfying f(n) ≤ c·g(n) for all sufficiently large n.",
        terminology=[
            {"term": "Upper Bound", "meaning": "A curve that stays at or above the algorithm's runtime for all n ≥ n₀."},
            {"term": "Threshold n₀", "meaning": "Input size past which the inequality holds permanently."},
            {"term": "Tight Upper Bound", "meaning": "The smallest standard class g(n) that still upper-bounds f(n)."},
        ],
        examples=[
            {"title": "Proof: 3n + 5 = O(n)", "description": "Choose c = 4, n₀ = 5. For all n ≥ 5: 3n + 5 ≤ 3n + n = 4n."},
            {"title": "Binary Search", "description": "Halves the search interval each step → O(log n)."},
        ],
        complexity={
            "time_best": "Upper-bound notation applies to any case (best, avg, worst)",
            "time_average": "Often stated using Big-O",
            "time_worst": "Most commonly paired with Big-O",
            "space": "Also expresses asymptotic space upper bounds",
            "explanation": "Big-O is a mathematical bound on functions—not exclusively 'worst case'.",
        },
        advantages=[
            "Compact, standardized notation understood across academia and industry.",
            "Guarantees an upper ceiling on growth for performance budgeting.",
        ],
        disadvantages=[
            "An overly loose upper bound (like calling O(n) 'O(n³)') hides real efficiency.",
        ],
        applications=[
            "API SLA guarantees, interview complexity analysis, textbook algorithm proofs.",
        ],
        common_mistakes=[
            "Equating Big-O strictly with 'worst case'. Big-O means upper bound; you can give a Big-O bound on best-case time too.",
            "Keeping lower-order terms like O(n² + n) instead of simplifying to O(n²).",
        ],
        faqs=[
            {"q": "Is 2n + 100 in O(n)?", "a": "Yes. With c = 3 and n₀ = 100, 2n + 100 ≤ 3n for all n ≥ 100."},
        ],
        revision_summary=[
            "Big-O: f(n) ≤ c·g(n) for all n ≥ n₀ (asymptotic upper bound).",
            "Drop constant coefficients and lower-order terms; aim for the tightest bound.",
        ],
    ),
    m1(
        topic_number=12,
        syllabus_exact="Big-Omega notation.",
        topic_type="theory",
        difficulty="beginner",
        estimated_minutes=12,
        learning_objectives=[
            "State the formal definition of Big-Omega (Ω) notation.",
            "Explain what asymptotic lower bounds tell us about algorithm limits.",
        ],
        tags=["big-omega", "asymptotic", "lower-bound"],
        prerequisites=["sec1-mod1-t11-big-o-notation"],
        introduction="While Big-O sets a ceiling on how slow an algorithm can grow, Big-Omega (Ω) sets a floor on how fast it can possibly be.",
        definition="A function f(n) is Ω(g(n)) if there exist positive constants c and n₀ such that f(n) ≥ c · g(n) ≥ 0 for all n ≥ n₀.",
        detailed_explanation="Big-Omega captures asymptotic lower bounds. For example, finding the minimum of an unsorted array must inspect every element at least once to be sure it did not miss a smaller value, so any correct algorithm is Ω(n). Comparison-based sorting has a famous lower bound of Ω(n log n) in the worst case—no comparison sort can beat it asymptotically.",
        intuitive_explanation="Big-Omega is like a minimum travel time guarantee: even with zero traffic, driving 120 miles at 60 mph takes at least 2 hours.",
        working_principle="Find constants c > 0 and n₀ ≥ 1 such that c·g(n) stays at or below f(n) for all n ≥ n₀.",
        terminology=[
            {"term": "Lower Bound", "meaning": "A curve that stays at or below the algorithm's runtime for all n ≥ n₀."},
            {"term": "Optimal Algorithm", "meaning": "An algorithm whose worst-case upper bound matches the problem's theoretical lower bound."},
        ],
        examples=[
            {"title": "Proof: 5n² + 2n = Ω(n²)", "description": "Choose c = 5, n₀ = 1. For all n ≥ 1: 5n² + 2n ≥ 5n²."},
            {"title": "Linear Search Lower Bound", "description": "If the target is at index 0, Linear Search finishes in Ω(1) time."},
        ],
        complexity={
            "time_best": "Often expressed with Ω",
            "time_average": "Can be lower-bounded with Ω",
            "time_worst": "Problem lower bounds use Ω (e.g., comparison sort is Ω(n log n))",
            "space": "Also bounds minimum memory needed",
            "explanation": "Ω tells you the minimum work required asymptotically.",
        },
        advantages=[
            "Identifies fundamental limits of problems so engineers stop chasing impossible speedups.",
        ],
        disadvantages=[
            "A loose lower bound like Ω(1) gives little practical insight about large worst-case runs.",
        ],
        applications=[
            "Proving optimality of Merge Sort (O(n log n) matches Ω(n log n) comparison bound).",
        ],
        common_mistakes=[
            "Equating Big-Omega solely with 'best case'. Ω is a lower bound on a function, not a specific input case.",
        ],
        faqs=[
            {"q": "If f(n) = O(g(n)) and f(n) = Ω(g(n)), what does that mean?", "a": "It means f(n) = Θ(g(n))—a tight asymptotic bound!"},
        ],
        revision_summary=[
            "Big-Omega (Ω): f(n) ≥ c·g(n) for all n ≥ n₀ (asymptotic lower bound).",
            "Used to state minimum guaranteed work and problem optimality.",
        ],
    ),
    m1(
        topic_number=13,
        syllabus_exact="Big-Theta notation.",
        topic_type="theory",
        difficulty="beginner",
        estimated_minutes=12,
        learning_objectives=[
            "State the formal definition of Big-Theta (Θ) notation.",
            "Distinguish when Θ applies versus when only O and Ω are known.",
        ],
        tags=["big-theta", "asymptotic", "tight-bound"],
        prerequisites=["sec1-mod1-t11-big-o-notation", "sec1-mod1-t12-big-omega-notation"],
        introduction="When an algorithm's growth is sandwiched cleanly between the same curve from above and below, Big-Theta (Θ) gives the most precise asymptotic description possible.",
        definition="A function f(n) is Θ(g(n)) if there exist positive constants c₁, c₂, and n₀ such that 0 ≤ c₁ · g(n) ≤ f(n) ≤ c₂ · g(n) for all n ≥ n₀.",
        detailed_explanation="Big-Theta holds if and only if f(n) is both O(g(n)) and Ω(g(n)). For instance, Merge Sort performs Θ(n log n) work across best, average, and worst cases—it never runs asymptotically faster or slower than n log n. By contrast, if an algorithm runs in O(n²) worst case and Ω(n) best case, you cannot say its overall runtime across all inputs is Θ(n²) without specifying the case (e.g., worst-case time is Θ(n²)).",
        intuitive_explanation="Think of Big-Theta as saying 'this algorithm grows right around g(n), give or take a constant multiplier'—tight from both top and bottom.",
        working_principle="Verify both upper bound (c₂·g(n)) and lower bound (c₁·g(n)) simultaneously beyond some n₀.",
        terminology=[
            {"term": "Tight Bound", "meaning": "An asymptotic bound that is simultaneously an upper and lower bound."},
            {"term": "Sandwich Inequality", "meaning": "c₁·g(n) ≤ f(n) ≤ c₂·g(n) for all n ≥ n₀."},
        ],
        examples=[
            {"title": "Proof: 3n² + 4n = Θ(n²)", "description": "For n ≥ 1: 3n² ≤ 3n² + 4n ≤ 7n², so c₁ = 3, c₂ = 7, n₀ = 1."},
            {"title": "Merge Sort", "description": "Always Θ(n log n) regardless of input order."},
        ],
        complexity={
            "time_best": "Θ(n log n) for Merge Sort",
            "time_average": "Θ(n log n) for Merge Sort",
            "time_worst": "Θ(n log n) for Merge Sort",
            "space": "Θ(n) auxiliary space for Merge Sort",
            "explanation": "Θ is strictly stronger and more informative than giving Big-O alone.",
        },
        advantages=[
            "Provides exact asymptotic growth without loose upper/lower slack.",
        ],
        disadvantages=[
            "Requires proving both upper and lower bounds, which is not always possible for complex heuristics.",
        ],
        applications=[
            "Formal algorithm analysis in academic papers and standard CS textbooks.",
        ],
        common_mistakes=[
            "Saying Θ means 'average case'. It means a tight bound on whichever function/case you are analyzing.",
        ],
        faqs=[
            {"q": "Why do developers mostly say Big-O instead of Big-Theta?", "a": "Informally, developers often use Big-O to mean tight upper bound, though Θ is mathematically more precise when both bounds match."},
        ],
        revision_summary=[
            "Big-Theta (Θ) = Big-O AND Big-Omega together.",
            "Formally: c₁·g(n) ≤ f(n) ≤ c₂·g(n) for all n ≥ n₀.",
        ],
    ),
    m1(
        topic_number=14,
        syllabus_exact="Best, average and worst-case analysis.",
        topic_type="theory",
        difficulty="beginner",
        estimated_minutes=12,
        learning_objectives=[
            "Distinguish best-case, average-case, and worst-case input scenarios.",
            "Explain why worst-case analysis is emphasized in system guarantees.",
        ],
        tags=["best-case", "average-case", "worst-case", "analysis"],
        prerequisites=["sec1-mod1-t11-big-o-notation"],
        introduction="On the exact same input size n, an algorithm can finish instantly on one arrangement of data and drag on another. Case analysis captures that spread.",
        definition="Case analysis evaluates an algorithm's performance under three input conditions for a fixed size n: Best case (minimum work), Average case (expected work over a distribution of inputs), and Worst case (maximum work).",
        detailed_explanation="Consider Linear Search on n elements. If the target is at index 0, it checks 1 element (Best: O(1)). If every position is equally likely and the target is present, it checks about (n+1)/2 elements on average (Average: O(n)). If the target is absent or at the very end, it checks all n elements (Worst: O(n)). Software engineers prioritize worst-case bounds for real-time systems and security (preventing adversarial slowdowns), while average-case bounds predict typical user experience (such as Quick Sort or Hash Tables).",
        intuitive_explanation="Checking your keys in a coat with 10 pockets: Best case—first pocket. Average case—about halfway through. Worst case—the very last pocket or they aren't there at all.",
        working_principle="Construct the input maximizing steps (worst), minimizing steps (best), and compute the probabilistic expectation E[T] across valid inputs (average).",
        terminology=[
            {"term": "Expected Runtime", "meaning": "Weighted average runtime over assumed input probabilities."},
            {"term": "Adversarial Input", "meaning": "Specifically crafted input designed to trigger worst-case behavior (e.g., already-sorted input for naive Quick Sort)."},
        ],
        examples=[
            {"title": "Insertion Sort", "description": "Best: O(n) on already-sorted input. Average/Worst: O(n²) on random/reverse-sorted input."},
            {"title": "Quick Sort", "description": "Best/Average: O(n log n). Worst: O(n²) with consistently terrible pivots."},
        ],
        complexity={
            "time_best": "Minimum operations for size n",
            "time_average": "Expected operations over typical inputs",
            "time_worst": "Maximum operations guaranteed not to be exceeded",
            "space": "Also varies by case (e.g., Quick Sort stack O(log n) avg vs O(n) worst)",
            "explanation": "Never confuse asymptotic notations (O, Ω, Θ) with input cases (best, average, worst).",
        },
        advantages=[
            "Worst case gives rock-solid reliability guarantees.",
            "Average case reflects realistic production throughput.",
        ],
        disadvantages=[
            "Average-case analysis relies on assumptions about input distribution that may fail in practice.",
        ],
        applications=[
            "Real-time aviation/medical software (worst-case), databases and caching (average-case).",
        ],
        common_mistakes=[
            "Relying on best-case time to judge an algorithm's practicality.",
            "Mixing up notation (O/Ω/Θ) with cases (worst/best/average).",
        ],
        faqs=[
            {"q": "Which case matters most in practice?", "a": "Worst case for hard guarantees and security; average case for day-to-day throughput when worst-case triggers are rare or mitigated."},
        ],
        revision_summary=[
            "Best = luckiest input; Average = expected input; Worst = hardest input.",
            "Always specify which case a complexity bound applies to.",
        ],
    ),
    m1(
        topic_number=15,
        syllabus_exact="Time-space trade-off.",
        topic_type="theory",
        difficulty="beginner",
        estimated_minutes=12,
        learning_objectives=[
            "Explain how extra memory can reduce execution time and vice versa.",
            "Recognize classic trade-offs in caching, hashing, sorting, and dynamic programming.",
        ],
        tags=["time-space-tradeoff", "optimization", "caching", "memoization"],
        prerequisites=["sec1-mod1-t09-time-complexity", "sec1-mod1-t10-space-complexity"],
        introduction="In computer science, speed and memory are rarely free at the same time—often you buy faster execution by spending extra memory, or save memory by recomputing work.",
        definition="A time-space trade-off is a design situation where reducing an algorithm's execution time requires increasing its memory usage, or reducing memory usage requires increasing execution time.",
        detailed_explanation="Classic examples abound. Storing a hash table of seen elements turns 'find duplicates' from O(n²) time / O(1) space into O(n) time / O(n) space. Memoizing Fibonacci results avoids exponential recomputation at the cost of a cache array. Precomputed lookup tables (like sine tables or database indexes) consume disk/RAM to answer queries instantaneously. Conversely, embedded microcontrollers with tiny RAM may recompute values on the fly rather than caching them.",
        intuitive_explanation="Keeping a cheat sheet on your desk (more space) lets you answer questions instantly (less time). Memorizing only formulas and re-deriving values saves desk space but takes longer.",
        working_principle="Introduce auxiliary indexing, precomputation, or memoization to eliminate redundant computation; or compress/recompute on demand to minimize footprint.",
        terminology=[
            {"term": "Memoization", "meaning": "Caching results of expensive function calls to avoid recomputing identical subproblems."},
            {"term": "Lookup Table", "meaning": "Precomputed array storing answers for fast O(1) retrieval."},
            {"term": "Compression", "meaning": "Trading CPU time to encode/decode data for smaller storage footprint."},
        ],
        examples=[
            {"title": "Two Sum Problem", "description": "Brute force: O(n²) time, O(1) space. Hash map: O(n) time, O(n) space."},
            {"title": "Merge Sort vs Insertion Sort", "description": "Merge Sort uses O(n) extra space for O(n log n) speed; Insertion Sort uses O(1) space but O(n²) worst-case time."},
        ],
        complexity={
            "time_best": "Reduced by caching/indexing",
            "time_average": "Typically drops a full complexity tier (e.g., O(n²) → O(n))",
            "time_worst": "Bounded by hardware memory limits",
            "space": "Increased by auxiliary tables/indexes",
            "explanation": "Engineering balances CPU cost against RAM/disk cost for the target platform.",
        },
        advantages=[
            "Massive latency reductions for read-heavy applications.",
            "Enables flexible optimization for either cloud servers (plenty of RAM) or embedded chips (scarce RAM).",
        ],
        disadvantages=[
            "Over-caching can increase memory pressure and hurt CPU cache locality.",
        ],
        applications=[
            "Database indexes, CDN caches, memoized dynamic programming, sparse matrix compression.",
        ],
        common_mistakes=[
            "Assuming more memory always speeds up code—huge lookup tables that miss CPU L1/L2 cache can actually run slower.",
        ],
        faqs=[
            {"q": "Is there a universally best trade-off?", "a": "No—it depends on whether your bottleneck is CPU cycles, latency, or available RAM."},
        ],
        revision_summary=[
            "More space often enables less time (hashing, memoization, indexes).",
            "Less space often requires more time (recomputation, in-place sorts, compression).",
        ],
    ),
    m1(
        topic_number=16,
        syllabus_exact="Recursion fundamentals.",
        topic_type="theory",
        difficulty="beginner",
        estimated_minutes=14,
        learning_objectives=[
            "Identify the base case and recursive case in any recursive definition.",
            "Explain why missing a base case causes infinite recursion and stack overflow.",
        ],
        tags=["recursion", "base-case", "foundations"],
        prerequisites=["sec1-mod1-t07-introduction-to-algorithms"],
        introduction="Recursion lets you solve a big problem by expressing it in terms of a smaller version of the exact same problem.",
        definition="Recursion is a programming and mathematical technique in which a function calls itself directly or indirectly until it reaches a terminating condition called the base case.",
        detailed_explanation="Every valid recursive function requires two essential parts: (1) Base Case—the smallest, directly solvable instance that stops further self-calls; (2) Recursive Case—a rule that breaks the current problem into strictly smaller subproblems and invokes the function on them, making guaranteed progress toward the base case. Without a reachable base case, each call pushes a new frame onto the call stack until memory runs out (Stack Overflow).",
        intuitive_explanation="Think of Russian nesting dolls (matryoshka). To open the whole set, you open the outer doll and repeat the exact same rule on the smaller doll inside—until you reach the tiniest solid doll (the base case).",
        working_principle="Calls descend (winding phase) shrinking the problem until hitting the base case, then return values propagate back up (unwinding phase) combining results.",
        terminology=[
            {"term": "Base Case", "meaning": "Stopping condition that returns a direct result without making another recursive call."},
            {"term": "Recursive Case", "meaning": "Branch that reduces the problem size and calls the function recursively."},
            {"term": "Stack Overflow", "meaning": "Runtime error caused when the call stack exceeds its allocated memory limit."},
        ],
        pseudocode="ALGORITHM Factorial(n)\n  if n <= 1 then return 1    // Base case\n  return n * Factorial(n - 1) // Recursive case",
        examples=[
            {"title": "Factorial", "description": "5! = 5 × 4! = 5 × 4 × 3! ... down to 1! = 1."},
            {"title": "Sum of Natural Numbers", "description": "sum(n) = n + sum(n - 1), with sum(0) = 0."},
        ],
        dry_run=[
            "Factorial(4) calls Factorial(3) → waits.",
            "Factorial(3) calls Factorial(2) → waits.",
            "Factorial(2) calls Factorial(1) → hits base case, returns 1.",
            "Factorial(2) returns 2 * 1 = 2.",
            "Factorial(3) returns 3 * 2 = 6.",
            "Factorial(4) returns 4 * 6 = 24.",
        ],
        code={
            "c": '#include <stdio.h>\nlong long factorial(int n) {\n    if (n <= 1) return 1;\n    return (long long)n * factorial(n - 1);\n}\nint main(void) {\n    printf("%lld\\n", factorial(5));\n    return 0;\n}',
            "cpp": '#include <iostream>\nlong long factorial(int n) {\n    if (n <= 1) return 1;\n    return static_cast<long long>(n) * factorial(n - 1);\n}\nint main() {\n    std::cout << factorial(5) << "\\n";\n}',
            "java": 'public class Factorial {\n    public static long factorial(int n) {\n        if (n <= 1) return 1L;\n        return (long) n * factorial(n - 1);\n    }\n    public static void main(String[] args) {\n        System.out.println(factorial(5));\n    }\n}',
            "python": 'def factorial(n: int) -> int:\n    if n < 0:\n        raise ValueError("n must be non-negative")\n    if n <= 1:\n        return 1\n    return n * factorial(n - 1)\n\nif __name__ == "__main__":\n    print(factorial(5))',
        },
        complexity={
            "time_best": "O(1) when n ≤ 1",
            "time_average": "O(n) for linear recursion like factorial",
            "time_worst": "O(n)",
            "space": "O(n) call-stack frames",
            "explanation": "Factorial makes n nested calls, keeping n frames alive on the stack simultaneously.",
        },
        advantages=[
            "Clean, concise code matching mathematical definitions.",
            "Natural fit for hierarchical structures like trees and graphs.",
        ],
        disadvantages=[
            "Consumes call-stack memory; risks stack overflow for very deep recursion.",
            "Function-call overhead is slightly higher than a simple loop.",
        ],
        applications=[
            "Tree traversals, divide-and-conquer sorting, backtracking puzzles, and parsing.",
        ],
        common_mistakes=[
            "Omitting or making the base case unreachable (e.g., forgetting to decrement n).",
            "Ignoring negative inputs that bypass `if (n == 0)`.",
        ],
        faqs=[
            {"q": "What is Python's default recursion limit?", "a": "Usually 1,000 frames, configurable with `sys.setrecursionlimit()` though iteration is safer for deep chains."},
        ],
        revision_summary=[
            "Every recursive function needs a base case and progress toward it.",
            "Each recursive call adds a frame to the call stack.",
        ],
    ),
    m1(
        topic_number=17,
        syllabus_exact="Recursive functions and their working.",
        topic_type="algorithm",
        difficulty="beginner",
        estimated_minutes=14,
        learning_objectives=[
            "Trace activation records pushed and popped during recursion.",
            "Distinguish direct, indirect, tail, and tree recursion.",
        ],
        tags=["recursion", "call-stack", "activation-record", "tail-recursion"],
        prerequisites=["sec1-mod1-t16-recursion-fundamentals"],
        visualizer_id="stack",
        introduction="Understanding exactly what happens inside memory when a function calls itself removes the mystery from recursion forever.",
        definition="Recursive functions work through the runtime call stack: each invocation creates an activation record (stack frame) storing its own parameters, local variables, and return address.",
        detailed_explanation="There are several forms of recursion: Direct recursion (A calls A), Indirect/Mutual recursion (A calls B which calls A), Tail recursion (the recursive call is the very last action before returning—compilers can sometimes optimize it to O(1) stack), and Tree/Branching recursion (a function calls itself multiple times per invocation, as in Fibonacci or Merge Sort). Crucially, every call gets its own isolated copy of local variables.",
        intuitive_explanation="Think of placing sticky notes on a spike. Every time you pause a task to start a smaller version, you pin a note remembering where you left off. When the smaller task finishes, you pull off the top note and resume right where it says.",
        working_principle="Push frame on call → evaluate condition → either return (pop frame) or call again (push new frame) → receive returned value in caller's suspended frame.",
        terminology=[
            {"term": "Activation Record (Stack Frame)", "meaning": "Memory block holding parameters, local variables, and return address for one function call."},
            {"term": "Tail Recursion", "meaning": "Recursion where no work remains after the recursive call returns."},
            {"term": "Tree Recursion", "meaning": "Recursion making two or more self-calls per invocation, creating a branching call tree."},
        ],
        pseudocode="ALGORITHM Fib(n)\n  if n <= 1 then return n\n  return Fib(n - 1) + Fib(n - 2)",
        examples=[
            {"title": "Direct Linear Recursion", "description": "factorial(n) makes 1 call per frame → linear call chain."},
            {"title": "Tree Recursion", "description": "fib(n) makes 2 calls per frame → exponential call tree without memoization."},
        ],
        dry_run=[
            "Fib(4) pushes frame(4) → calls Fib(3) and Fib(2).",
            "Fib(3) calls Fib(2) and Fib(1).",
            "Fib(2) calls Fib(1) → returns 1, Fib(0) → returns 0 → sum = 1.",
            "Fib(3) gets 1 + 1 = 2.",
            "Second branch Fib(2) recomputes 1 + 0 = 1.",
            "Fib(4) returns 2 + 1 = 3.",
        ],
        code={
            "c": '#include <stdio.h>\nint fib(int n) {\n    if (n <= 1) return n;\n    return fib(n - 1) + fib(n - 2);\n}\nint main(void) {\n    printf("%d\\n", fib(6));\n    return 0;\n}',
            "cpp": '#include <iostream>\nint fib(int n) {\n    if (n <= 1) return n;\n    return fib(n - 1) + fib(n - 2);\n}\nint main() {\n    std::cout << fib(6) << "\\n";\n}',
            "java": 'public class Fib {\n    public static int fib(int n) {\n        if (n <= 1) return n;\n        return fib(n - 1) + fib(n - 2);\n    }\n    public static void main(String[] args) {\n        System.out.println(fib(6));\n    }\n}',
            "python": 'def fib(n: int) -> int:\n    if n <= 1:\n        return n\n    return fib(n - 1) + fib(n - 2)\n\nif __name__ == "__main__":\n    print(fib(6))',
        },
        complexity={
            "time_best": "O(1) for n ≤ 1",
            "time_average": "O(2^n) for naive recursive Fibonacci",
            "time_worst": "O(2^n)",
            "space": "O(n) maximum stack depth",
            "explanation": "Each call branches into two smaller calls, creating ~2^n total calls, though only at most n frames are alive on the stack at once.",
        },
        advantages=[
            "Each frame is cleanly isolated with its own local state.",
            "Makes divide-and-conquer and backtracking traces transparent.",
        ],
        disadvantages=[
            "Naive tree recursion recomputes overlapping subproblems massively.",
        ],
        applications=[
            "Compiler design, recursive descent parsers, DFS, and Merge/Quick Sort.",
        ],
        common_mistakes=[
            "Confusing total calls (2^n) with peak stack depth (n) for naive Fibonacci.",
        ],
        faqs=[
            {"q": "Does Python optimize tail recursion automatically?", "a": "No. Python intentionally skips tail-call elimination to preserve full tracebacks."},
        ],
        revision_summary=[
            "Recursion operates via stack frames (activation records).",
            "Types: direct, indirect, tail, and tree recursion.",
            "Stack space equals peak recursion depth, not total number of calls.",
        ],
    ),
    m1(
        topic_number=18,
        syllabus_exact="Recursion versus iteration.",
        topic_type="comparison",
        difficulty="beginner",
        estimated_minutes=12,
        learning_objectives=[
            "Compare recursion and iteration on time, space, readability, and safety.",
            "Know when to convert a recursive solution into an iterative loop.",
        ],
        tags=["recursion", "iteration", "comparison"],
        prerequisites=["sec1-mod1-t17-recursive-functions-and-their-working"],
        introduction="Any problem solvable recursively can also be solved iteratively with an explicit loop (and stack if needed). Knowing which to pick is a core engineering judgment.",
        definition="Recursion repeats computation via self-calling functions and the implicit call stack; iteration repeats computation via explicit loop constructs (`for`, `while`) updating state variables in place.",
        detailed_explanation="Iteration generally wins on raw speed and memory efficiency because it reuses a single stack frame (O(1) space for simple loops) and avoids function-call overhead. Recursion shines when the problem itself is inherently hierarchical or branching—tree traversals, backtracking, and divide-and-conquer—where an iterative version would have to manually manage an explicit stack and often looks more cluttered.",
        intuitive_explanation="Iteration is counting stairs step by step with a tally counter. Recursion is asking the person one stair down how many stairs remain, then adding one when they answer.",
        working_principle="Recursion uses the system call stack (implicit LIFO); iteration updates loop counters and accumulators in a single frame.",
        terminology=[
            {"term": "Implicit Stack", "meaning": "Runtime call stack automatically managed by the language for function calls."},
            {"term": "Explicit Stack", "meaning": "A programmer-created stack data structure used to simulate recursion iteratively."},
        ],
        examples=[
            {"title": "Linear Factorial", "description": "Iterative uses O(1) space and zero call overhead; recursive uses O(n) stack space."},
            {"title": "Binary Tree Traversal", "description": "Recursive inorder traversal is 4 lines; iterative requires managing a manual stack."},
        ],
        code={
            "c": '#include <stdio.h>\nlong long fact_iter(int n) {\n    long long res = 1;\n    for (int i = 2; i <= n; i++) res *= i;\n    return res;\n}\nint main(void) { printf("%lld\\n", fact_iter(5)); return 0; }',
            "cpp": '#include <iostream>\nlong long factIter(int n) {\n    long long res = 1;\n    for (int i = 2; i <= n; ++i) res *= i;\n    return res;\n}\nint main() { std::cout << factIter(5) << "\\n"; }',
            "java": 'public class FactIter {\n    public static long factIter(int n) {\n        long res = 1;\n        for (int i = 2; i <= n; i++) res *= i;\n        return res;\n    }\n    public static void main(String[] args) { System.out.println(factIter(5)); }\n}',
            "python": 'def fact_iter(n: int) -> int:\n    res = 1\n    for i in range(2, n + 1):\n        res *= i\n    return res\n\nif __name__ == "__main__":\n    print(fact_iter(5))',
        },
        complexity={
            "time_best": "O(1) for n ≤ 1",
            "time_average": "O(n) for both factorial versions",
            "time_worst": "O(n)",
            "space": "Iteration: O(1); Recursion: O(n) stack",
            "explanation": "Both have identical asymptotic time for factorial, but iteration eliminates stack memory growth.",
        },
        advantages=[
            "Iteration: O(1) space for linear tasks, no stack overflow risk, lower overhead.",
            "Recursion: cleaner expression for trees, divide-and-conquer, and backtracking.",
        ],
        disadvantages=[
            "Iteration: verbose for branching/backtracking problems.",
            "Recursion: extra stack space and risk of stack overflow on deep inputs.",
        ],
        applications=[
            "Use iteration for simple counting/array scans; use recursion for trees, graphs, and parsing.",
        ],
        common_mistakes=[
            "Using naive recursion in production for huge linear chains (e.g., traversing a 1-million-node linked list).",
        ],
        faqs=[
            {"q": "Is recursion always slower than iteration?", "a": "Usually slightly slower due to call overhead unless the compiler applies tail-call optimization."},
        ],
        revision_summary=[
            "Iteration = loops, O(1) extra space, fast, no stack overflow.",
            "Recursion = self-calls, call stack overhead, clearest on hierarchical problems.",
        ],
    ),
    m1(
        topic_number=19,
        syllabus_exact="Applications of recursion.",
        topic_type="application",
        difficulty="beginner",
        estimated_minutes=14,
        learning_objectives=[
            "Recognize classic CS domains where recursion provides the cleanest solution.",
            "Trace the Tower of Hanoi recursive algorithm.",
        ],
        tags=["recursion", "applications", "hanoi", "backtracking", "divide-and-conquer"],
        prerequisites=["sec1-mod1-t16-recursion-fundamentals"],
        introduction="Recursion is not just a classroom exercise—it underpins compilers, sorting algorithms, file systems, and AI search.",
        definition="Applications of recursion include algorithms and structures whose definition is naturally self-similar, such as divide-and-conquer sorting, tree/graph traversals, backtracking, and nested expression parsing.",
        detailed_explanation="Major applications include: (1) Divide-and-Conquer algorithms like Merge Sort, Quick Sort, and Binary Search; (2) Tree & Graph algorithms such as inorder/preorder/postorder traversal and DFS; (3) Backtracking puzzles including N-Queens, Sudoku, and maze solving; (4) Mathematical recurrences like Tower of Hanoi, GCD, and modular exponentiation; (5) System tasks like traversing nested directory trees and JSON/HTML DOM parsing.",
        intuitive_explanation="Any time you say 'solve the left half, solve the right half, then combine' or 'do this for a folder and every subfolder inside it', you are thinking recursively.",
        working_principle="Decompose a complex task into self-similar subproblems until reaching trivial leaves, then combine or backtrack cleanly.",
        terminology=[
            {"term": "Divide and Conquer", "meaning": "Split input into independent subproblems, solve recursively, and merge results."},
            {"term": "Backtracking", "meaning": "Explore choices recursively and undo them immediately when hitting a dead end."},
        ],
        pseudocode="ALGORITHM Hanoi(n, src, aux, dst)\n  if n == 1 then\n    move disk 1 from src to dst\n    return\n  Hanoi(n - 1, src, dst, aux)\n  move disk n from src to dst\n  Hanoi(n - 1, aux, src, dst)",
        examples=[
            {"title": "Tower of Hanoi (3 disks)", "description": "Takes 2³ - 1 = 7 moves following the recursive decomposition."},
            {"title": "Directory Tree Walk", "description": "A function prints files in a folder and calls itself on each subfolder."},
        ],
        dry_run=[
            "Hanoi(2, A, B, C):",
            "1. Hanoi(1, A, C, B) → move disk 1 from A to B.",
            "2. Move disk 2 from A to C.",
            "3. Hanoi(1, B, A, C) → move disk 1 from B to C.",
            "Total moves = 2² - 1 = 3.",
        ],
        code={
            "c": '#include <stdio.h>\nvoid hanoi(int n, char src, char aux, char dst) {\n    if (n == 1) { printf("Move 1: %c -> %c\\n", src, dst); return; }\n    hanoi(n - 1, src, dst, aux);\n    printf("Move %d: %c -> %c\\n", n, src, dst);\n    hanoi(n - 1, aux, src, dst);\n}\nint main(void) { hanoi(3, \'A\', \'B\', \'C\'); return 0; }',
            "cpp": '#include <iostream>\nvoid hanoi(int n, char src, char aux, char dst) {\n    if (n == 1) { std::cout << "Move 1: " << src << " -> " << dst << "\\n"; return; }\n    hanoi(n - 1, src, dst, aux);\n    std::cout << "Move " << n << ": " << src << " -> " << dst << "\\n";\n    hanoi(n - 1, aux, src, dst);\n}\nint main() { hanoi(3, \'A\', \'B\', \'C\'); }',
            "java": 'public class Hanoi {\n    public static void hanoi(int n, char src, char aux, char dst) {\n        if (n == 1) { System.out.println("Move 1: " + src + " -> " + dst); return; }\n        hanoi(n - 1, src, dst, aux);\n        System.out.println("Move " + n + ": " + src + " -> " + dst);\n        hanoi(n - 1, aux, src, dst);\n    }\n    public static void main(String[] args) { hanoi(3, \'A\', \'B\', \'C\'); }\n}',
            "python": 'def hanoi(n: int, src: str, aux: str, dst: str, moves=None):\n    if moves is None:\n        moves = []\n    if n == 1:\n        moves.append((1, src, dst))\n        return moves\n    hanoi(n - 1, src, dst, aux, moves)\n    moves.append((n, src, dst))\n    hanoi(n - 1, aux, src, dst, moves)\n    return moves\n\nif __name__ == "__main__":\n    print(hanoi(3, "A", "B", "C"))',
        },
        complexity={
            "time_best": "O(1) for n = 1",
            "time_average": "O(2^n) for Tower of Hanoi",
            "time_worst": "O(2^n) — exactly 2^n - 1 moves",
            "space": "O(n) call-stack depth",
            "explanation": "Recurrence T(n) = 2T(n-1) + 1 solves directly to 2^n - 1 moves, with maximum stack depth n.",
        },
        advantages=[
            "Captures self-similar problems like Hanoi, ASTs, and file trees concisely.",
        ],
        disadvantages=[
            "Exponential tasks remain inherently slow even when written cleanly.",
        ],
        applications=[
            "Compilers, filesystem crawlers, sorting algorithms, game-tree search, and fractals.",
        ],
        common_mistakes=[
            "Swapping auxiliary and destination pegs incorrectly in Tower of Hanoi.",
        ],
        faqs=[
            {"q": "How many moves does Tower of Hanoi take for 64 disks?", "a": "2^64 - 1 ≈ 1.84 × 10^19 moves—roughly 585 billion years at one move per second!"},
        ],
        revision_summary=[
            "Core uses: Divide & Conquer, Trees/DFS, Backtracking, Parsing, and Filesystems.",
            "Tower of Hanoi requires 2^n - 1 moves and O(n) stack space.",
        ],
    ),
]

if __name__ == "__main__":
    write_module_topics(SEC_ID, MOD_ID, TOPICS)
