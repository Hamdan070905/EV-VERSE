import React, { useRef } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { OrbitControls, ContactShadows } from "@react-three/drei";
import * as THREE from "three";

// Reusable wheel component with angular velocity linked directly to vehicle road speed
function Wheel({ position, isSteering = false, vehicleStateRef }) {
  const wheelGroupRef = useRef();
  const wheelMeshRef = useRef();

  useFrame((_, delta) => {
    if (!vehicleStateRef.current) return;
    const { speedMps, roadSlope } = vehicleStateRef.current;

    // Wheel angular velocity: omega = v / r (wheel radius = 0.34m)
    if (wheelMeshRef.current && speedMps > 0.001) {
      const angularVelocity = speedMps / 0.34;
      wheelMeshRef.current.rotation.x -= angularVelocity * delta;
    }

    // Front wheels slight reactive steering angle on incline/lateral road dynamics
    if (isSteering && wheelGroupRef.current) {
      const targetSteer = Math.sin(roadSlope * 2) * 0.08;
      wheelGroupRef.current.rotation.y = THREE.MathUtils.damp(
        wheelGroupRef.current.rotation.y,
        targetSteer,
        4,
        delta
      );
    }
  });

  return (
    <group position={position} ref={wheelGroupRef}>
      <group ref={wheelMeshRef}>
        {/* Tire rubber */}
        <mesh rotation={[0, 0, Math.PI / 2]} castShadow>
          <cylinderGeometry args={[0.34, 0.34, 0.22, 32]} />
          <meshStandardMaterial color="#0c1017" roughness={0.9} />
        </mesh>

        {/* Rim alloy - satin automotive titanium */}
        <mesh rotation={[0, 0, Math.PI / 2]} position={[0, 0, 0]}>
          <cylinderGeometry args={[0.20, 0.20, 0.235, 32]} />
          <meshStandardMaterial color="#889cb0" metalness={0.92} roughness={0.15} />
        </mesh>

        {/* Spoke details with cyan aerodynamic aero-blade accent */}
        {[0, Math.PI / 3, (2 * Math.PI) / 3].map((angle, idx) => (
          <mesh key={idx} rotation={[angle, 0, Math.PI / 2]} position={[0, 0, 0]}>
            <boxGeometry args={[0.035, 0.36, 0.238]} />
            <meshStandardMaterial color="#00e5ff" metalness={0.7} roughness={0.25} />
          </mesh>
        ))}

        {/* Hub cap */}
        <mesh rotation={[0, 0, Math.PI / 2]} position={[0, 0, 0]}>
          <cylinderGeometry args={[0.075, 0.075, 0.245, 24]} />
          <meshStandardMaterial color="#101824" metalness={0.8} />
        </mesh>
      </group>
    </group>
  );
}

// 3D EV Body with pitch damping, suspension heave, and powertrain indicators
function VehicleModel({ vehicleStateRef }) {
  const chassisRef = useRef();
  const batteryPackRef = useRef();
  const motorHousingRef = useRef();
  const brakeLightMatRef = useRef();
  const headLightMatRef = useRef();

  useFrame((_, delta) => {
    if (!vehicleStateRef.current || !chassisRef.current) return;
    const s = vehicleStateRef.current;

    // Pitch responds to road gradient and dynamic acceleration squat / braking dive
    const targetPitch = -(s.roadSlope * 0.95) + (s.acceleration * 0.04) - (s.brake * 0.09);
    chassisRef.current.rotation.x = THREE.MathUtils.damp(
      chassisRef.current.rotation.x,
      targetPitch,
      5,
      delta
    );

    // Subtle vertical suspension vibration responsive to speed
    const roadRumble = s.speedMps > 0.1 ? Math.sin(Date.now() * 0.03) * Math.min(0.012, s.speedMps * 0.0003) : 0;
    const targetSuspensionY = 0.05 + roadRumble - (s.brake * 0.02);
    chassisRef.current.position.y = THREE.MathUtils.damp(
      chassisRef.current.position.y,
      targetSuspensionY,
      6,
      delta
    );

    // Dynamic brake lights glow intensity
    if (brakeLightMatRef.current) {
      const brakeIntensity = s.brake > 0.05 ? 3.5 : (s.speedMps > 0.1 ? 0.8 : 0.4);
      brakeLightMatRef.current.emissiveIntensity = THREE.MathUtils.damp(
        brakeLightMatRef.current.emissiveIntensity,
        brakeIntensity,
        10,
        delta
      );
    }

    // Battery pack energy & thermal glow
    if (batteryPackRef.current) {
      const isThermalCritical = s.thermalStatus === "CRITICAL";
      const isThermalWarning = s.thermalStatus === "WARNING";
      const targetEmissive = isThermalCritical
        ? new THREE.Color("#ff3366")
        : isThermalWarning
        ? new THREE.Color("#ffb300")
        : new THREE.Color("#00e5ff");

      batteryPackRef.current.material.emissive.lerp(targetEmissive, delta * 3);
      const baseIntensity = 0.25 + Math.min(0.7, Math.abs(s.motorKw) / 80);
      batteryPackRef.current.material.emissiveIntensity = THREE.MathUtils.damp(
        batteryPackRef.current.material.emissiveIntensity,
        baseIntensity,
        4,
        delta
      );
    }

    // Electric motor housing glow (front/mid axle powertrain)
    if (motorHousingRef.current) {
      const motorEmissive = s.motorTemp > 85 ? new THREE.Color("#ff3366") : new THREE.Color("#00e5ff");
      motorHousingRef.current.material.emissive.lerp(motorEmissive, delta * 3);
      motorHousingRef.current.material.emissiveIntensity = THREE.MathUtils.damp(
        motorHousingRef.current.material.emissiveIntensity,
        0.3 + Math.min(1.0, Math.abs(s.motorKw) / 60),
        5,
        delta
      );
    }
  });

  return (
    <group ref={chassisRef} position={[0, 0.05, 0]}>
      {/* VEHICLE CHASSIS BODY - Deep Matte Carbon Automotive Styling */}
      <mesh position={[0, 0.72, 0]} castShadow receiveShadow>
        <boxGeometry args={[1.86, 0.58, 3.85]} />
        <meshStandardMaterial
          color="#121820"
          metalness={0.7}
          roughness={0.35}
          envMapIntensity={0.8}
        />
      </mesh>

      {/* CABIN / GREENHOUSE */}
      <mesh position={[0, 1.25, -0.15]} castShadow>
        <boxGeometry args={[1.56, 0.52, 2.15]} />
        <meshStandardMaterial
          color="#0a0f16"
          metalness={0.85}
          roughness={0.15}
        />
      </mesh>

      {/* WINDSHIELD (Smoked privacy glass) */}
      <mesh position={[0, 1.25, 0.94]} rotation={[-Math.PI / 6, 0, 0]}>
        <planeGeometry args={[1.48, 0.62]} />
        <meshPhysicalMaterial
          color="#162230"
          transparent
          opacity={0.85}
          roughness={0.1}
          metalness={0.9}
        />
      </mesh>

      {/* REAR WINDSHIELD */}
      <mesh position={[0, 1.25, -1.24]} rotation={[Math.PI / 6, 0, 0]}>
        <planeGeometry args={[1.48, 0.62]} />
        <meshPhysicalMaterial
          color="#162230"
          transparent
          opacity={0.85}
          roughness={0.1}
          metalness={0.9}
        />
      </mesh>

      {/* AERODYNAMIC FRONT NOSE & HOOD */}
      <mesh position={[0, 0.68, 1.88]} rotation={[0.1, 0, 0]} castShadow>
        <boxGeometry args={[1.82, 0.38, 0.55]} />
        <meshStandardMaterial color="#0f151c" metalness={0.75} roughness={0.35} />
      </mesh>

      {/* HEADLIGHTS (Clean Laser Cyan LED Strip) */}
      <mesh position={[0, 0.72, 2.16]}>
        <boxGeometry args={[1.72, 0.06, 0.05]} />
        <meshStandardMaterial
          ref={headLightMatRef}
          color="#ffffff"
          emissive="#00e5ff"
          emissiveIntensity={1.8}
        />
      </mesh>

      {/* BRAKE LIGHTS (Automotive Red LED Bar) */}
      <mesh position={[0, 0.82, -1.94]}>
        <boxGeometry args={[1.72, 0.08, 0.06]} />
        <meshStandardMaterial
          ref={brakeLightMatRef}
          color="#ff1a35"
          emissive="#ff1a35"
          emissiveIntensity={0.8}
        />
      </mesh>

      {/* UNDERBODY HIGH-VOLTAGE BATTERY PACK CASING */}
      <mesh ref={batteryPackRef} position={[0, 0.32, 0]} castShadow>
        <boxGeometry args={[1.52, 0.16, 2.75]} />
        <meshStandardMaterial
          color="#060c14"
          metalness={0.85}
          roughness={0.3}
          emissive="#00e5ff"
          emissiveIntensity={0.35}
        />
      </mesh>

      {/* ELECTRIC TRACTION MOTOR & GEARBOX ENCLOSURE */}
      <mesh ref={motorHousingRef} position={[0, 0.42, 1.15]}>
        <cylinderGeometry args={[0.22, 0.22, 0.75, 24]} />
        <meshStandardMaterial
          color="#141c28"
          metalness={0.8}
          roughness={0.25}
          emissive="#00e5ff"
          emissiveIntensity={0.4}
        />
      </mesh>

      {/* FOUR WHEEL ASSEMBLIES */}
      <Wheel position={[-0.96, 0.34, 1.25]} isSteering={true} vehicleStateRef={vehicleStateRef} />
      <Wheel position={[0.96, 0.34, 1.25]} isSteering={true} vehicleStateRef={vehicleStateRef} />
      <Wheel position={[-0.96, 0.34, -1.25]} isSteering={false} vehicleStateRef={vehicleStateRef} />
      <Wheel position={[0.96, 0.34, -1.25]} isSteering={false} vehicleStateRef={vehicleStateRef} />
    </group>
  );
}

// Infinite road grid running backward to simulate forward vehicle velocity
function RoadGrid({ vehicleStateRef }) {
  const gridRef = useRef();

  useFrame((_, delta) => {
    if (!gridRef.current || !vehicleStateRef.current) return;
    const { speedMps } = vehicleStateRef.current;
    if (speedMps > 0.001) {
      gridRef.current.position.z = (gridRef.current.position.z - speedMps * delta) % 4.0;
    }
  });

  return (
    <group ref={gridRef} position={[0, 0, 0]}>
      <gridHelper
        args={[80, 80, "#00e5ff", "#121d2a"]}
        position={[0, 0, 0]}
      />
    </group>
  );
}

function Scene({ vehicleStateRef }) {
  return (
    <>
      {/* Studio Automotive Lighting */}
      <ambientLight intensity={0.45} />
      <directionalLight
        position={[6, 8, 7]}
        intensity={1.2}
        castShadow
        shadow-mapSize={[1024, 1024]}
        shadow-camera-left={-5}
        shadow-camera-right={5}
        shadow-camera-top={5}
        shadow-camera-bottom={-5}
      />
      <directionalLight position={[-6, 4, -5]} intensity={0.5} color="#00e5ff" />
      <directionalLight position={[0, -2, 0]} intensity={0.2} color="#00e5ff" />

      {/* Vehicle Model */}
      <VehicleModel vehicleStateRef={vehicleStateRef} />

      {/* Dynamic Road Grid */}
      <RoadGrid vehicleStateRef={vehicleStateRef} />

      {/* Ground Contact Shadow */}
      <ContactShadows
        position={[0, 0.01, 0]}
        opacity={0.65}
        scale={10}
        blur={1.8}
        far={3.5}
      />

      <OrbitControls
        enablePan={false}
        minDistance={3.5}
        maxDistance={12}
        maxPolarAngle={Math.PI / 2 - 0.05}
        autoRotate={false}
      />
    </>
  );
}

export default function Vehicle3D({
  speed = 0,
  acceleration = 0,
  roadSlope = 0,
  brake = 0,
  soc = 90,
  motorKw = 0,
  motorTemp = 25,
  thermalStatus = "NORMAL"
}) {
  const vehicleStateRef = useRef({
    speedKmh: 0,
    speedMps: 0,
    acceleration: 0,
    roadSlope: 0,
    brake: 0,
    soc: 90,
    motorKw: 0,
    motorTemp: 25,
    thermalStatus: "NORMAL"
  });

  const speedNum = Math.max(0, Number(speed) || 0);
  vehicleStateRef.current.speedKmh = speedNum;
  vehicleStateRef.current.speedMps = speedNum / 3.6;
  vehicleStateRef.current.acceleration = Number(acceleration) || 0;
  vehicleStateRef.current.roadSlope = Number(roadSlope) || 0;
  vehicleStateRef.current.brake = Number(brake) || 0;
  vehicleStateRef.current.soc = Number(soc) || 0;
  vehicleStateRef.current.motorKw = Number(motorKw) || 0;
  vehicleStateRef.current.motorTemp = Number(motorTemp) || 25;
  vehicleStateRef.current.thermalStatus = thermalStatus || "NORMAL";

  return (
    <Canvas
      shadows
      camera={{
        position: [5.2, 3.2, 6.2],
        fov: 38,
      }}
      dpr={[1, 1.5]}
      gl={{ antialias: true, powerPreference: "high-performance" }}
    >
      <Scene vehicleStateRef={vehicleStateRef} />
    </Canvas>
  );
}
