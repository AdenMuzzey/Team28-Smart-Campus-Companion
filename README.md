# Team 28 smart campus companion
**Team: Aden Muzzey, Devon Hamm, Matthew Uttecht**

**Project manager: Eunsil Cho**

**Project sponsor: Dr. Reza Mehrabian**

[docs]: https://shop.unitree.com/products/unitree-go2

## 1. System Context
### 1.1 Problem and goal
The Smart Campus Companion is a legged robot, built on a [Unitree Go2 Pro][docs], that leads visitors on friendly tours of the South Dakota Mines campus. For a visitor, it is a guide that is easy to talk to, answers questions about the campus, walks them from place to place, and stays safe around people. The project combines three capabilities on one platform: natural spoken conversation, waypoint-based movement across campus, and safe handling of failures. Two qualities guide every decision:

• Safe: the robot must protect itself and the people around it at all times.

• Friendly: it must have an easy-to-talk-to personality when it interacts with visitors.

### 1.2 Users and Stakeholders
Our users for this project will be a combination of the tour guides and visitors. 

The department is highly invested in the success of this project. 

### 1.3 Key constraints
• Failure must be handled gracefully and any use of the e-stop must immediately halt movement.

• Use of technology other than the robot must be within reason and obtainable.

### 1.4 Ecosystem, environment and physical limits
The design builds on the Go2 Pro’s software interfaces: the Sport Client for movement and a ROS 2 topic set for audio, video, lidar, mapping and robot state. A conversation pipeline on a separate central command host adds speech and language. Campus information (locations, organizations, majors, campus life and history) supplies the knowledge, and campus GPS coordinates support movement between buildings.
The robot works among pedestrians, including travel between buildings, so it must find walkable ground and avoid obstacles and people. Size, weight, power and thermal limits are those of the commercial Go2 Pro. The robot will not work on wet, dusty, or spongy ground (essentially, keep to sidewalks). The conversation stack will need about 8–12 GB RAM/VRAM.

## 2. Architecture Fundamentals
### 2.1 Major components
• Unitree Go2 Pro: legged base with top lidar, video and the Sport Client motion interface; carries its own onboard computer and a rear port for wired access

• Pipecat (Conversational AI Framework)

• Whisper (Speech to Text)

• Ollama running Llama 3.2 3B (LLM)

• Kokoro (text to speech)

• SLAM (simultaneous localization and mapping)

• RViz 2 (detailed localization maps for testing)

• ROS 2 (linking sensing, navigation and the robot)

### 2.2 How the components interact
• Conversation flow: visitor speech is captured as audio on the robot, Pipecat transports it between the robot and central command, Whisper converts it to text, and a sentiment-analysis step decides whether it is general discussion or a tour command. General discussion goes to the language model, and Kokoro turns the reply back into audio. A tour command adjusts the route instead.

• Movement flow: when a tour starts, navigation places a waypoint, checks the robot’s position, and moves through the Sport Client, repeating until the tour finishes. A verbal command can name a new location, which becomes a new waypoint.

• Sensing flow: lidar and video feed SLAM. The CDR names the ROS 2 topic groups Personality, Sport client, Location, Video and Lidar, with SLAM and Navigation as subscribers.

### 2.3 Architectural patterns
• Streaming pipeline (Pipecat): speech recognition, language model and speech synthesis are separate stages, so each can be swapped or version-locked independently.

• Publish/subscribe (ROS 2): sensors publish topics and SLAM and Navigation subscribe, keeping subsystems decoupled.

• Finite-state machines: conversation and movement planning are each specified as state machines, which makes every transition and recovery path explicit (Section 7.1).

• Retrieval-augmented generation: answers draw on campus data rather than the model’s memory alone.

• Layered control: the Sport Client sits above the robot’s own locomotion control, so the team avoids low-level movement.

### 2.4 Maintainability
The dog will continue getting security updates from unitree and regular cleaning after excursions will keep the robot working well. The tech stack is (mostly) open source. Since the remote server will be run on the campus servers, it will require no upkeep from users. Information about the campus can be updated with a web crawler looking at the school website.

## 3. Design Decisions

### Decision 1: Unitree Go2 Pro as the Robot Platform

| Consideration | Evaluation |
|---|---|
| **Alternatives** | Custom quadruped, wheeled platform, Unitree Go2 Pro |
| **Selection Criteria** | Availability, development time, existing software support |
| **Decision** | Unitree Go2 Pro |
| **Rationale** | Provides an existing locomotion platform and integrated sensing capabilities, reducing the need to develop low-level robotics systems from scratch. |
| **Trade-offs** | Reliance on proprietary interfaces and limitations of the provided movement API. |

### Decision 2: Local Language Model Using Ollama

| Consideration | Evaluation |
|---|---|
| **Alternatives** | Cloud-hosted LLM, locally hosted LLM, rule-based conversation |
| **Selection Criteria** | Privacy, internet dependency, cost, performance |
| **Decision** | Ollama running Llama 3.2 3B |
| **Rationale** | Enables locally hosted conversational AI without depending on external LLM services, improving privacy and reducing reliance on internet connectivity. |
| **Trade-offs** | Requires sufficient computational resources and may provide lower response quality than larger models. |

### Decision 3: ROS 2 for Robot Communication

| Consideration | Evaluation |
|---|---|
| **Alternatives** | Custom communication system, direct SDK integration, ROS 2 |
| **Selection Criteria** | Modularity, compatibility, development support |
| **Decision** | ROS 2 |
| **Rationale** | Provides a standardized communication framework between sensors, localization, and navigation components, supporting a modular system architecture. |
| **Trade-offs** | Introduces additional configuration requirements and integration complexity. |

### Decision 4: Waypoint Navigation Instead of Side-Following

| Consideration | Evaluation |
|---|---|
| **Alternatives** | Side-following system, waypoint-based navigation |
| **Selection Criteria** | Modularity, compatibility, availability |
| **Decision** | Waypoint-based navigation |
| **Rationale** | Provides greater control over robot movement and enables more intentional, predictable navigation between predefined locations. |
| **Trade-offs** | Requires additional development effort and time to implement and maintain the waypoint navigation system. |

## 4. Component Design
### 4.1 Robot platform and motion interface
• Responsibility: locomotion and sensing; exposes high-level movement (walk upright, Free Avoid, sit and rise) through the Sport Client.

• Inputs and outputs: takes movement commands; publishes robot state, lidar, video and audio on ROS 2 topics (for example /sportmodecmd, /sportmodestate, /utlidar/cloud, /frontvideostream, /audio).

• Dependencies and interfaces: the Unitree SDK Sport Client, which connects to the robot through a named network interface; the ROS 2 topic set; a rear port for wired access.

### 4.2 Conversation pipeline
• Responsibility: hold conversations that are multi-turn and contextualized. Handle tour commands translated into major navigational decisions.

• Inputs and outputs: visitor audio in; response audio and tour adjustments out.

• Dependencies: Python, Pipecat, Whisper, Ollama with Llama 3.2 3B, Kokoro, the knowledge base, central command hardware and the protected campus network.

• Pattern and requirements: streaming pipeline driven by the Conversation AI state machine (Section 7.1); it must feel fluid, which depends on connectivity, strong hardware, standardized data and appropriately sized models.

### 4.3 Perception and localization
• Responsibility: estimate where the robot is and build a map with SLAM, which combines the lidar point cloud with video; record data for later use.

• Inputs and outputs: lidar and video in; location and grid map out.

• Dependencies and interfaces: ROS 2 topics such as /utlidar/cloud, /mapping/grid_map and /frontvideostream; RViz 2 for visualization, storage, later testing and imaging.

### 4.4 Safety and failure management
• Responsibility: keep the robot and others safe through obstacle and pedestrian avoidance, a staged failure response and a manual override.

• Failure response: report the problem; identify its severity; power off if potentially dangerous; attempt to correct the issue automatically; if that fails, wait for outside help.

• Manual override: immediate stop in case of any failure, including a severe collision, plus rear-port access for diagnostics and development.

• Status: intended functionality; collision detection and stopping performance are not yet verified.

## 5. Data Considerations
Speech, language and voice processing run on the central command host; audio and sensor data move over Pipecat streaming and ROS 2 topics on the protected campus network. Campus data uses a standardized format. Storage size is 100GB and must cover the knowledge base and recordings. 
Visitor memory requires explicit consent. Hostile or off-topic input is limited by restricting the topic range.
Retention periods and deletion of visitor memory are 1 year.

| Data Type | Source | Destination | Purpose |
| :--- | :--- | :--- | :--- |
| **Audio** | Robot microphone | Conversation pipeline | Speech recognition |
| **Text** | Whisper | Intent classification / LLM | Understanding visitor requests |
| **Campus information** | Campus database | RAG / LLM | Grounded responses |
| **Sensor data** | Robot lidar and camera | ROS 2 / SLAM | Localization and mapping |
| **Navigation data** | SLAM / GPS | Navigation subsystem | Waypoint planning |
| **Movement commands** | Navigation subsystem | Sport Client | Robot movement |

## 6. Technical Implementation
| Subsystem | Technology | Implementation |
| :--- | :--- | :--- |
| **Robot hardware** | Unitree Go2 Pro | Physical robot platform |
| **Motion control** | Unitree Sport Client | High-level locomotion commands |
| **Robot communication** | ROS 2 | Sensor and subsystem communication |
| **Mapping** | SLAM | Localization and map generation |
| **Visualization** | RViz 2 | Map inspection and testing |
| **Speech recognition** | Whisper | Audio-to-text |
| **Language model** | Ollama / Llama 3.2 3B | Conversational processing |
| **Speech synthesis** | Kokoro | Text-to-audio |
| **Pipeline management** | Pipecat | Conversation pipeline orchestration |

## 7. Behavioral Aspects
### 7.1 Key workflows
Conversation AI state machine. The system loads essential data, then waits for input. Spoken input is transcribed and classified: general discussion goes to the language model, tour commands go to route adjustment. After each response, personalized data is logged and prior context reloaded.
The table below lists the same transitions.

### 7.2 Errors and edge cases
• Failure: report, identify severity, power off if potentially dangerous, attempt automatic correction, then wait for outside help.

• Collision or any severe failure: immediate stop through the manual override.

• Poor waypoint: the Check Positioning state sends the robot back to waypoint placement.

• Visitors stop: the robot waits rather than continuing.

• Obstacles and pedestrians: avoided using Free Avoid and safe stops.

• Sequencing between conversation and navigation: designated priority of action.

• Hostile or off-topic input: limited by restricting the topic range.

• Weak connectivity: a Wi-Fi extension is being considered.

## 8. Verification and Validation

### 8.1. Conversation Testing

**Testing Method:**  
Conduct a survey using a 1–10 rating scale to evaluate the robot's conversational capabilities.

**Evaluation Criteria:**
- Accuracy and knowledge
- Conversational quality
- Personality and tone

### 8.2. Local Movement Testing

**Testing Method:**  
Create a grid of waypoints within a 20 ft × 20 ft square and command the robot to navigate to each waypoint.

**Evaluation Criteria:**
- Ability to define specific waypoints.
- Ability to navigate to each designated waypoint.
- Consistency and accuracy of waypoint navigation.

### 8.3. Campus-Wide Movement Testing

**Testing Method:**  
Navigate between five different campus buildings using GPS coordinates.

**Evaluation Criteria:**
- Ability to navigate to at least five distinct campus locations.
- Ability to move between buildings using GPS coordinates.

### 8.4. Safety Testing

**Testing Method:**  
Begin bench testing early in development, followed by integrated system validation in March.

**Evaluation Criteria:**
- Reliable obstacle avoidance.
- Reliable pedestrian avoidance.
- Functional manual override.
- Functional emergency stop system.

### 8.5. Final Validation

**Testing Method:**  
Conduct full visitor interactions and demonstrate autonomous tours to 5–10 predefined destinations.

**Evaluation Criteria:**
- Successful visitor interaction.
- Ability to complete tours across predefined destinations.
- Integration of conversational AI, navigation, and safety systems.

**Target Completion:**  
Complete the robot by late March.

## 9. Risks and Mitigations
The use of AI models brings with it many risks, here is a list of some that are notable: 

• Hallucinations:
Limit the topic range; ground answers in campus data through RAG

• Model quality over time:
Lock the versions used in the pipeline

• Hostile user input:
Limit the topic range

• Aged information:
Update the campus information

• Licensing:
Address the license of each model and tool

• Memory accuracy and privacy:
Hard-coded memory of interactions; explicit consent

• Connectivity:
Wi-Fi extension (potential)

• Physical failure or collision:
Staged failure response, manual override, obstacle avoidance

• Safety functions unverified:
Bench checks starting early, integrated validation in March

## 10. Ideation and Research

### Decision 1: Waypoint-Based Navigation Instead of Intelligent Side Follow

#### Background
The Unitree Go2 Pro includes an Intelligent Side Follow system, which allows the robot to follow a person. However, this system does not support leading a person or independently navigating between destinations. Since our goal is to have the robot guide visitors rather than simply follow them, we decided not to use this built-in functionality.

#### Alternatives Considered
We researched several approaches to implementing autonomous navigation, including:
- Unitree's built-in Intelligent Side Follow system.
- Third-party autonomous navigation software.
- Custom-built AI systems responsible for the robot's navigation and decision-making.
- Waypoint-based navigation using predefined GPS coordinates and locations.

#### Decision
Implement a custom waypoint-based navigation system using ROS 2.

#### Rationale
Several alternatives were either outside the scope of the project or presented additional limitations. Waypoint-based navigation provides greater control over the robot's movement and allows it to lead visitors between predefined destinations.

An important part of our initial research involved identifying the project's requirements and determining what the robot actually needed to accomplish. Initially, we intended for the robot to independently conduct entire campus tours. As the project developed, we shifted toward a support role in which the robot assists human tour guides.

This change helped establish measurable requirements, including the ability to navigate to a minimum of five different locations across campus.

#### Trade-offs
- Requires custom development and integration.
- Requires additional testing and validation.
- Does not provide the immediate functionality of an existing follow system.

### Decision 2: Offboard Computing Architecture

#### Background
The Unitree Go2 Pro includes an onboard NVIDIA Jetson Orin Nano. Our project expands the robot's capabilities by introducing two computationally demanding systems:

1. **Navigation and Follow System:** Responsible for autonomous navigation, waypoint management, and movement.
2. **Conversational AI System:** Responsible for speech recognition, language processing, and generating spoken responses.

Running both systems entirely on the onboard computer would place significant demands on its computational resources. This could result in excessive battery consumption, reduced performance, and potential thermal limitations.

#### Alternatives Considered
- Run all processing directly on the onboard Jetson Orin Nano.
- Offload all processing to an external computer.
- Distribute processing between the onboard computer and an external computer.

#### Decision
Implement a distributed computing architecture that separates navigation processing from conversational AI processing.

#### Rationale
Safety and reliability are the highest priorities of this project. We determined that distributing computational workloads would provide a more reliable architecture while reducing the demands placed on the robot's onboard hardware.

The selected architecture divides responsibilities as follows:

**Onboard Processing:**
- Macro-level navigation decisions.
- Micro-level movement adjustments.
- Direct control of robot movement.
- Execution of navigation commands.

**Offboard Processing:**
- Conversational AI pipeline.
- Speech recognition and transcription.
- Language model processing.
- Generation of spoken responses and vocal adjustments.

Keeping navigation and movement processing onboard allows the robot to handle its movement locally, while the external computer manages the computationally intensive conversational pipeline.

#### Trade-offs
- Requires communication between onboard and offboard systems.
- Introduces dependence on network connectivity for conversational functionality.
- Requires additional integration between distributed software components.

### Decision 3: Locally Hosted Open-Source Conversational AI

#### Background
There are many available large language models and AI services, including OpenAI, Grok, and Claude. These services provide high-quality language processing and can simplify development by providing ready-to-use APIs.

However, relying on externally hosted AI services introduces several limitations. Information must be transmitted over the internet for processing, raising privacy concerns. Additionally, if an external provider experiences an outage or loses connectivity, the conversational component of our product becomes unavailable.

Since this project is intended to operate within a campus environment, maintaining control over user information and system availability is important.

#### Alternatives Considered
- Cloud-hosted LLM services such as OpenAI, Grok, and Claude.
- Locally hosted open-source language models.
- Rule-based conversational systems.

#### Decision
Use locally hosted open-source AI services, specifically:
- **Ollama:** For running the language model locally.
- **Llama 3.2 3B:** As the conversational language model.
- **Whisper:** For speech recognition and transcription.

#### Rationale
We decided to use locally hosted services to maintain greater ownership and control over our product.

Running these services locally allows conversational processing to remain within the campus network rather than depending on external AI providers. This prioritizes user privacy, reduces reliance on third-party services, and allows the university to retain greater control over the system.

Additionally, using open-source software avoids the recurring costs associated with some commercial AI services and provides greater flexibility for future development.

#### Trade-offs
- Smaller locally hosted models may provide lower response quality than larger cloud-based models.
- Requires sufficient local computational resources.
- Requires additional setup, configuration, and maintenance.
- Speech recognition and language processing performance depend on available hardware.
- External network access is still necessary for communication between the onboard robot and offboard computer.

## 11. Design History and Artifacts
Changes from the PDR to the CDR: moved away from the intelligent side-follow system; defined the navigation and control algorithm more precisely; communicated with the robot and ran preliminary tests; completed a successful conversational AI proof of concept.

Plan going forward: CDR in November 2026; Local AI ready by the end of December; voice commands ready by the end of February; complete robot by late March; fair demonstration and documentation in April 2027 (Section 7).

Artifacts available from the CDR: Conversation AI and Movement Planning state machines (Section 6.1), development timeline (Section 11), ROS 2 topic listing, Sport Client code sample and campus map. Recommended by the guide, still to produce: system context diagram, component architecture diagram, data flow diagram, sequence diagrams, class and module diagrams, bill of materials, integration test plan, deployment plan and maintenance procedures.

## 12. Timeline
| Function / Workstream | Nov 2026 | Dec 2026 | Jan 2027 | Feb 2027 | Mar 2027 | Apr 2027 |
|-----------------------|:--------:|:--------:|:--------:|:--------:|:--------:|:--------:|
| System design & robot setup | 🟩 | 🟩 | | | | |
| Local AI & campus knowledge | | 🟩 | 🟩 | | | |
| Campus mapping & localization | | 🟩 | 🟩 | | | |
| Waypoint navigation | | | 🟩 | 🟩 | | |
| Voice commands & speech | | | 🟩 | 🟩 | | |
| Visitor check-in & memory | | | | 🟩 | 🟩 | |
| Person-following & waiting | | | | 🟩 | 🟩 | |
| Obstacle avoidance & safe stops | | | | 🟩 | 🟩 | |
| Tour guidance & return home | | | | | 🟩 | 🟩 |
| Full system integration | | | | | 🟩 | 🟩 |
| Final robot validation | | | | | | 🟩 |
| Fair demo & documentation | | | | | | 🟩 |

https://shop.unitree.com/products/unitree-go2
