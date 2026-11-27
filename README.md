# Team 28 smart campus companion
**Team: Aden Muzzey, Devon Hamm,Matthew Uttecht**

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


https://shop.unitree.com/products/unitree-go2
