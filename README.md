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
Decision 1: Unitree Go2 Pro as the robot platform
Consideration	Evaluation
Alternatives	Custom quadruped, wheeled platform, Unitree Go2 Pro
Selection criteria	Availability, development time, existing software support
Decision	Unitree Go2 Pro
Rationale	Provides an existing locomotion platform and sensing capabilities, reducing the need to develop low-level robotics systems
Trade-offs	Reliance on proprietary interfaces and limitations of the provided movement API

Decision 2: Local language model using Ollama
Consideration	Evaluation
Alternatives	Cloud-hosted LLM, local LLM, rule-based conversation
Selection criteria	Privacy, internet dependency, cost, performance
Decision	Ollama running Llama 3.2 3B
Rationale	Enables locally hosted conversational AI without depending on external LLM services
Trade-offs	Requires sufficient computational resources and may have lower response quality than larger models

Decision 3: ROS 2 for robot communication
Consideration	Evaluation
Alternatives	Custom communication system, direct SDK integration, ROS 2
Selection criteria	Modularity, compatibility, development support
Decision	ROS 2
Rationale	Provides standardized communication between sensors, localization, and navigation
Trade-offs	Introduces additional configuration and integration complexity

Decision 4: Utilizing Waypoints instead of Side Follow System
Consideration	Evaluation
Selection criteria	Modularity, compatibility, Availability
Decision	Waypoints
Rationale	Allows far greater control over movement and intentional navigation
Trade-offs	Requires personal development and time investment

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
Speech, language and voice processing run on the central command host; audio and sensor data move over Pipecat streaming and ROS 2 topics on the protected campus network. Campus data uses a standardized format. Storage size is \\TODO and must cover the knowledge base and recordings. 
Visitor memory requires explicit consent. Hostile or off-topic input is limited by restricting the topic range.
Retention periods and deletion of visitor memory are \\TODO.

Data                       type                	  Source                	        Destination	Purpose
Audio          	      Robot microphone	          Conversation                    pipeline	Speech recognition
Text	                 Whisper	                  Intent classification / LLM     Understanding visitor requests
Campus               information	                Campus database	RAG / LLM    	  Grounded responses
Sensor data  	      Robot lidar and camera	      ROS 2 / SLAM	                  Localization and mapping
Navigation data      	SLAM / GPS        	        Navigation subsystem	          Waypoint planning
Movement commands    	Navigation subsystem	      Sport Client	                  Robot movement

## 6. Technical Implementation
Subsystem	                  Technology	          Implementation
Robot hardware	            Unitree Go2 Pro	      Physical robot platform
Motion control	            Unitree Sport Client	High-level locomotion commands
Robot communication	        ROS 2	                Sensor and subsystem communication
Mapping                    	SLAM	                Localization and map generation
Visualization	              RViz 2	              Map inspection and testing
Speech recognition	        Whisper	              Audio-to-text
Language model	            Ollama / Llama 3.2 3B	Conversational processing
Speech synthesis	          Kokoro	              Text-to-audio
Pipeline management	        Pipecat	              Conversation pipeline orchestration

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
Conversation:
Survey with 1–10 ratings for accuracy and knowledge, conversational quality, and personality and tone; random on-campus sampling
Satisfactory discourse, strong knowledge base, response quality (pass thresholds \\TODO)

Local Movement:
Place a grid of waypoints in a 20 ft by 20 ft square and move to all of them
Ability to place and move to specific waypoints
Campus Wide Movement:
Move between 5 different buildings using GPS coordinates
At least 5 different campus locations

Safety:
Bench checks starting early; integrated validation in March
Obstacle and pedestrian avoidance, manual override and emergency stops work

Final validation:
Full visitor interaction and tours to 5–10 predefined destinations
Complete robot by late March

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
Unitree has an Intelligent Side Follow system, though we will not be using it as it only allows for the robot to follow and not lead. We researched various different ways that we could implement the autonomy with some of the options being outside autonomous programs, custom built AI to handle everything but decided those were outside of our scope or had other issues. When we were doing research a large part was identifying requirements and what the dog actually had to do. We initially went into this intending for the dog to be able to operate tours entirely on its own and then we switched to having it act more as support for human tour guides. We also attached numbers such as being able to navigate to minimum 5 different locations on campus. 

The Go2 Pro includes an onboard jetson orin nano. Our product upgrades the Go2 Pro by creating two new systems a navigation/follow and conversational ai system. Each of these are computationally significant. When ran on this same board it will easily drain the battery, if not overheat the board. Functionally, an off board solution offloading computation power is necessary. The most important part of this project is the safety of the people and robot. Culminating with the decision where onboard the robot will compute the macro and micro navigational adjustments. Offboard our conversational pipeline will handle conversations and vocal adjustments spoken with the robot.

For LLM selection there are many choices available openAI, grok, claude, etc.. These models offer high accuracy and a more streamline development. These models, however, do not guarantee privacy of our information. Using these models our information would be sent over the internet for use. If their service goes offline, our entire product (conversational ai portion) is offline. In order to fully own our product we decided to use open source free services (ollama and whisper) that we run locally. Since we are running locally we can guarantee that our product is fully contained within our campus network. This prioritizes user privacy and campus ownership of the product.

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
