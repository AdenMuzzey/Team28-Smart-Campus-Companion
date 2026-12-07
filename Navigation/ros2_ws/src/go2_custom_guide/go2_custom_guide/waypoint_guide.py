import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from tf2_ros import Buffer, TransformListener
import math

class DynamicWaypointGuide(Node):
    def __init__(self):
        super().__init__('dynamic_waypoint_guide')
        self.navigator = BasicNavigator()
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.recorded_waypoints = []

    def get_current_pose(self) -> PoseStamped | None:
        """Reads the robot's live (x, y, yaw) in the map frame."""
        try:
            t = self.tf_buffer.lookup_transform('map', 'base_link', rclpy.time.Time())
            pose = PoseStamped()
            pose.header.frame_id = 'map'
            pose.header.stamp = self.get_clock().now().to_msg()
            pose.pose.position.x = t.transform.translation.x
            pose.pose.position.y = t.transform.translation.y
            pose.pose.orientation = t.transform.rotation
            return pose
        except Exception as e:
            self.get_logger().warn(f'TF lookup failed: {e}')
            return None

    def drop_breadcrumb_waypoint(self):
        """Places/saves a waypoint at the robot's current location during navigation."""
        current = self.get_current_pose()
        if current:
            self.recorded_waypoints.append(current)
            self.get_logger().info(
                f'Placed waypoint #{len(self.recorded_waypoints)} at '
                f'({current.pose.position.x:.2f}, {current.pose.position.y:.2f})'
            )

    def navigate_with_custom_logic(self, target_pose: PoseStamped):
        """Sends a waypoint and runs custom logic while moving."""
        self.navigator.waitUntilNav2Active()
        self.navigator.goToPose(target_pose)

        last_drop_dist = None
        while not self.navigator.isTaskComplete():
            feedback = self.navigator.getFeedback()
            if feedback:
                dist = feedback.distance_remaining
                # Example dynamic logic: drop a breadcrumb waypoint every 2.0 meters
                if last_drop_dist is None or abs(last_drop_dist - dist) >= 2.0:
                    self.drop_breadcrumb_waypoint()
                    last_drop_dist = dist

                # Example preemption: trigger custom logic 0.5m before reaching goal
                if dist < 0.5:
                    self.get_logger().info('Approaching waypoint—preparing next transition...')
                    # You could call self.navigator.goToPose(next_pose) here for seamless chaining

            rclpy.spin_once(self, timeout_sec=0.1)

        result = self.navigator.getResult()
        if result == TaskResult.SUCCEEDED:
            self.get_logger().info('Waypoint reached!')

def create_pose_stamped(navigator, x: float, y: float, yaw_rad: float) -> PoseStamped:
    """Creates a PoseStamped in the 'map' frame from 2D coordinates and yaw (radians)."""
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.header.stamp = navigator.get_clock().now().to_msg()
    
    # Position in meters
    pose.pose.position.x = float(x)
    pose.pose.position.y = float(y)
    pose.pose.position.z = 0.0
    
    # Convert yaw (radians) to a 2D quaternion
    pose.pose.orientation.x = 0.0
    pose.pose.orientation.y = 0.0
    pose.pose.orientation.z = math.sin(yaw_rad / 2.0)
    pose.pose.orientation.w = math.cos(yaw_rad / 2.0)
    
    return pose

def create_relative_pose(self, forward_meters: float, angle_offset_rad: float = 0.0) -> PoseStamped:
    """Places a waypoint relative to the dog's current position and heading."""
    t = self.tf_buffer.lookup_transform('map', 'base_link', rclpy.time.Time())
    
    curr_x = t.transform.translation.x
    curr_y = t.transform.translation.y
    
    # Extract current yaw from the TF quaternion
    q = t.transform.rotation
    curr_yaw = math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))
    
    target_yaw = curr_yaw + angle_offset_rad
    target_x = curr_x + forward_meters * math.cos(target_yaw)
    target_y = curr_y + forward_meters * math.sin(target_yaw)
    
    return create_pose_stamped(self.navigator, target_x, target_y, target_yaw)


def main(args=None):
    rclpy.init(args=args)
    node = DynamicWaypointGuide()
    # Example: call your navigation method here
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()