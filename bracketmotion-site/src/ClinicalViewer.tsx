import {
  forwardRef,
  useCallback,
  useEffect,
  useImperativeHandle,
  useMemo,
  useRef,
  useState,
} from "react";
import { Canvas, useFrame, useThree, type ThreeEvent } from "@react-three/fiber";
import {
  Box3,
  CatmullRomCurve3,
  Group,
  Mesh,
  Euler,
  MeshStandardMaterial,
  Object3D,
  Quaternion,
  Shape,
  Vector3,
} from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { TransformControls } from "three/addons/controls/TransformControls.js";
import { fdiForToothId, type PhotoMatchState, type PhotoToothOffset } from "./photoMatch";

const MODEL_URL =
  "https://raw.githubusercontent.com/organui/teeth-3d/f2cfe96f19dba7ec3982f2b06e6a34a1f6670450/public/models/teeth.glb";

type ViewName = "Front" | "Right" | "Left" | "Upper" | "Lower";
type TransformMode = "translate" | "rotate";

type StoredTransform = {
  position: Vector3;
  quaternion: Quaternion;
};

export type ClinicalViewerHandle = {
  setView: (view: ViewName) => void;
  showInitial: () => void;
  showTarget: () => void;
  previewMovement: () => void;
};

type Props = {
  onSelectionChange?: (label: string | null) => void;
  photoFit?: PhotoMatchState | null;
  onPhotoToothEdit?: (fdi: string, edit: PhotoToothOffset) => void;
  selectedFdi?: string | null;
  onSelectFdi?: (fdi: string | null) => void;
  readOnly?: boolean;
  showGingiva?: boolean;
  showBrackets?: boolean;
  showArchwire?: boolean;
  modelUrl?: string; // Research-only local blob URL; normal product keeps its reference model
};

function isTooth(object: Object3D) {
  const id = String(object.userData.structureId || object.name || "");
  return (
    id.includes("incisor") ||
    id.includes("canine") ||
    id.includes("premolar") ||
    id.includes("molar")
  );
}

function isReferenceGingiva(object: Object3D) {
  const id = String(object.userData.structureId || object.name || "");
  return id === "upper-gum" || id === "lower-gum";
}

function labelFor(object: Object3D | null) {
  if (!object) return null;
  const id = String(object.userData.structureId || object.name || "");
  if (!id) return "Selected tooth";
  return id
    .split("-")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
}

function cloneModel(source: Group, researchModel = false) {
  const copy = source.clone(true);

  copy.traverse((object) => {
    if (!(object instanceof Mesh)) return;

    if (!isTooth(object) && !isReferenceGingiva(object)) {
      object.visible = false;
      return;
    }

    // The original gingiva stays visible, but only teeth are selectable.
    if (isReferenceGingiva(object)) object.raycast = () => {};

    if (Array.isArray(object.material)) {
      object.material = object.material.map((material) => material.clone());
    } else {
      object.material = object.material.clone();
    }

    if (researchModel) {
      // The original photo-derived GLB stores tooth vertices in arch coordinates.
      // Center only each tooth's OWN geometry; otherwise rotation swings it
      // around the world's origin instead of the crown.
      object.geometry.computeBoundingBox();
      const box = object.geometry.boundingBox;
      if (!box || box.isEmpty()) throw new Error("Research tooth has no finite crown bounds");
      const center = box.getCenter(new Vector3());
      const extent = box.getSize(new Vector3());
      object.geometry = object.geometry.clone();
      object.geometry.translate(-center.x, -center.y, -center.z);
      object.position.add(center.multiply(object.scale).applyQuaternion(object.quaternion));
      object.userData.bmCorrectionLimit = Math.max(extent.x, extent.y, extent.z) * 0.4;
    }

    object.userData.bmBase = {
      position: object.position.clone(),
      quaternion: object.quaternion.clone(),
    } satisfies StoredTransform;

    object.userData.bmTarget = {
      position: object.position.clone(),
      quaternion: object.quaternion.clone(),
    } satisfies StoredTransform;
  });

  return copy;
}

function disposeModel(model: Group) {
  model.traverse((object) => {
    if (!(object instanceof Mesh)) return;
    object.geometry.dispose();
    const materials = Array.isArray(object.material)
      ? object.material
      : [object.material];
    materials.forEach((material) => material.dispose());
  });
}

function SceneModel({
  model,
  selected,
  onSelect,
}: {
  model: Group;
  selected: Object3D | null;
  onSelect: (object: Object3D) => void;
}) {
  useEffect(() => {
    model.traverse((object) => {
      if (!(object instanceof Mesh) || !isTooth(object)) return;

      const materials = Array.isArray(object.material)
        ? object.material
        : [object.material];

      materials.forEach((material) => {
        if (!(material instanceof MeshStandardMaterial)) return;

        const selectedTooth = object === selected;
        material.emissive.set(selectedTooth ? "#6d4cf5" : "#000000");
        material.emissiveIntensity = selectedTooth ? 0.34 : 0;
        material.roughness = 0.55;
        material.needsUpdate = true;
      });
    });
  }, [model, selected]);

  return (
    <primitive
      object={model}
      onClick={(event: ThreeEvent<MouseEvent>) => {
        if (event.delta > 5 || !isTooth(event.object)) return;
        event.stopPropagation();
        onSelect(event.object);
      }}
    />
  );
}

// Visual-only crown-surface illustration, not a clinical bonding or force prescription.
function roundedRectangle(width: number, height: number, radius: number) {
  const halfW = width / 2;
  const halfH = height / 2;
  const r = Math.min(radius, halfW, halfH);
  const shape = new Shape();
  shape.moveTo(-halfW + r, -halfH);
  shape.lineTo(halfW - r, -halfH);
  shape.quadraticCurveTo(halfW, -halfH, halfW, -halfH + r);
  shape.lineTo(halfW, halfH - r);
  shape.quadraticCurveTo(halfW, halfH, halfW - r, halfH);
  shape.lineTo(-halfW + r, halfH);
  shape.quadraticCurveTo(-halfW, halfH, -halfW, halfH - r);
  shape.lineTo(-halfW, -halfH + r);
  shape.quadraticCurveTo(-halfW, -halfH, -halfW + r, -halfH);
  return shape;
}

function RoundedMetalBlock({
  width, height, depth, radius, position,
}: {
  width: number;
  height: number;
  depth: number;
  radius: number;
  position: [number, number, number];
}) {
  const shape = useMemo(
    () => roundedRectangle(width, height, radius),
    [width, height, radius],
  );
  const bevel = Math.min(depth * 0.1, radius * 0.28);
  return (
    <mesh position={[position[0], position[1], position[2] - depth / 2]} raycast={() => {}}>
      <extrudeGeometry args={[shape, {
        depth,
        bevelEnabled: true,
        bevelSegments: 2,
        bevelSize: bevel,
        bevelThickness: bevel,
      }]} />
      <meshStandardMaterial color="#c9cdd2" metalness={0.88} roughness={0.24} />
    </mesh>
  );
}

// Shared appliance coordinate contract: X = mesiodistal / slot axis,
// Y = occlusogingival, Z = facial/outward, origin = archwire slot center.
function BracketHook({
  width, height, depth, upper, distalSign,
}: {
  width: number;
  height: number;
  depth: number;
  upper: boolean;
  distalSign: -1 | 1;
}) {
  const gingival = upper ? 1 : -1;
  const curve = useMemo(() => new CatmullRomCurve3([
    new Vector3(distalSign * width * 0.37, gingival * height * 0.28, depth * 0.08),
    new Vector3(distalSign * width * 0.45, gingival * height * 0.43, depth * 0.18),
    new Vector3(distalSign * width * 0.39, gingival * height * 0.6, depth * 0.27),
  ]), [width, height, depth, gingival, distalSign]);

  return (
    <mesh raycast={() => {}}>
      <tubeGeometry args={[curve, 12, Math.max(width * 0.032, 0.00045), 6, false]} />
      <meshStandardMaterial color="#c4c8ce" metalness={0.9} roughness={0.23} />
    </mesh>
  );
}

function TwinBracketBody({
  fdi, size, widthScale, heightScale, depthScale, hook = false,
}: {
  fdi: string;
  size: number;
  widthScale: number;
  heightScale: number;
  depthScale: number;
  hook?: boolean;
}) {
  const upper = Number(fdi[0]) <= 2;
  const quadrant = Number(fdi[0]);
  const distalSign: -1 | 1 = quadrant === 1 || quadrant === 4 ? -1 : 1;
  const width = size * 1.42 * widthScale;
  const height = size * 1.03 * heightScale;
  const depth = size * depthScale;
  const wingWidth = width * 0.31;
  const wingHeight = height * 0.34;
  const wingX = width * 0.255;
  const wingY = height * 0.285;
  const padDepth = depth * 0.28;

  return (
    <group>
      <RoundedMetalBlock
        width={width * 0.96}
        height={height * 0.84}
        depth={padDepth}
        radius={height * 0.1}
        position={[0, 0, -depth * 0.38]}
      />
      {([-1, 1] as const).flatMap((xSide) =>
        ([-1, 1] as const).map((ySide) => (
          <RoundedMetalBlock
            key={`${xSide}:${ySide}`}
            width={wingWidth}
            height={wingHeight}
            depth={depth * 0.72}
            radius={wingHeight * 0.18}
            position={[xSide * wingX, ySide * wingY, depth * 0.04]}
          />
        )),
      )}
      <mesh position={[0, 0, 0]} raycast={() => {}}>
        <boxGeometry args={[width * 0.76, height * 0.115, depth * 0.18]} />
        <meshStandardMaterial color="#535b64" metalness={0.84} roughness={0.29} />
      </mesh>
      {hook && (
        <BracketHook
          width={width}
          height={height}
          depth={depth}
          upper={upper}
          distalSign={distalSign}
        />
      )}
    </group>
  );
}

function IncisorTwinBracket({ fdi, size }: { fdi: string; size: number }) {
  const upper = Number(fdi[0]) <= 2;
  const central = fdi[1] === "1";
  const widthScale = central ? (upper ? 1.12 : 0.98) : (upper ? 0.98 : 0.9);
  return (
    <TwinBracketBody
      fdi={fdi}
      size={size}
      widthScale={widthScale}
      heightScale={upper ? 1 : 0.94}
      depthScale={0.5}
    />
  );
}

function CanineTwinBracket({ fdi, size }: { fdi: string; size: number }) {
  const upper = Number(fdi[0]) <= 2;
  return (
    <TwinBracketBody
      fdi={fdi}
      size={size}
      widthScale={0.92}
      heightScale={upper ? 1.12 : 1.06}
      depthScale={0.56}
      hook
    />
  );
}

function PremolarTwinBracket({ fdi, size }: { fdi: string; size: number }) {
  const firstPremolar = fdi[1] === "4";
  return (
    <TwinBracketBody
      fdi={fdi}
      size={size}
      widthScale={0.84}
      heightScale={0.94}
      depthScale={0.6}
      hook={firstPremolar}
    />
  );
}

function MolarBuccalTube({ fdi, size }: { fdi: string; size: number }) {
  const upper = Number(fdi[0]) <= 2;
  const secondMolar = fdi[1] === "7";
  const width = size * (secondMolar ? 1.2 : 1.32);
  const height = size * (upper ? 0.68 : 0.64);
  const depth = size * 0.68;
  const padDepth = depth * 0.24;

  return (
    <group>
      <RoundedMetalBlock
        width={width * 1.08}
        height={height * 1.16}
        depth={padDepth}
        radius={height * 0.16}
        position={[0, 0, -depth * 0.42]}
      />
      <RoundedMetalBlock
        width={width}
        height={height}
        depth={depth * 0.74}
        radius={height * 0.16}
        position={[0, 0, -depth * 0.02]}
      />
      <mesh position={[0, 0, depth * 0.36]} raycast={() => {}}>
        <boxGeometry args={[width * 0.72, height * 0.16, depth * 0.08]} />
        <meshStandardMaterial color="#4f5760" metalness={0.82} roughness={0.3} />
      </mesh>
      <mesh
        position={[0, (upper ? 1 : -1) * height * 0.34, depth * 0.08]}
        rotation={[0, 0, Math.PI / 2]}
        raycast={() => {}}
      >
        <cylinderGeometry args={[height * 0.095, height * 0.095, width * 0.58, 10]} />
        <meshStandardMaterial color="#bfc5cb" metalness={0.9} roughness={0.24} />
      </mesh>
    </group>
  );
}

function ApplianceIllustration({
  model, fit, brackets, archwire,
}: {
  model: Group;
  fit: PhotoMatchState | null;
  brackets: boolean;
  archwire: boolean;
}) {
  const surfaces = useMemo(() => {
    type RawSurface = {
      id: string;
      center: Vector3;
      extent: Vector3;
      size: number;
    };
    type Surface = {
      id: string;
      point: Vector3;
      size: number;
      yaw: number;
    };
    const upper: RawSurface[] = [];
    const lower: RawSurface[] = [];

    model.updateWorldMatrix(true, true);
    model.traverse((object) => {
      if (!(object instanceof Mesh) || !isTooth(object)) return;
      const fdi = fdiForToothId(String(object.userData.structureId || object.name || ""));
      if (!fdi || fit?.absent.includes(fdi)) return;

      const bounds = new Box3().setFromObject(object);
      if (bounds.isEmpty()) return;
      const center = bounds.getCenter(new Vector3());
      const extent = bounds.getSize(new Vector3());
      const size = Math.max(0.003, Math.min(extent.x, extent.y) * 0.3);
      (Number(fdi[0]) <= 2 ? upper : lower).push({ id: fdi, center, extent, size });
    });

    upper.sort((a, b) => a.center.x - b.center.x);
    lower.sort((a, b) => a.center.x - b.center.x);

    const placeArch = (arch: RawSurface[]): Surface[] => {
      if (!arch.length) return [];
      const archCenter = arch.reduce(
        (sum, entry) => sum.add(entry.center),
        new Vector3(),
      ).multiplyScalar(1 / arch.length);

      return arch.map((entry, index) => {
        const previous = arch[Math.max(0, index - 1)]?.center ?? entry.center;
        const next = arch[Math.min(arch.length - 1, index + 1)]?.center ?? entry.center;
        const tangent = next.clone().sub(previous);
        tangent.y = 0;
        if (tangent.lengthSq() < 1e-8) tangent.set(1, 0, 0);
        tangent.normalize();

        const outward = new Vector3(-tangent.z, 0, tangent.x);
        const radial = entry.center.clone().sub(archCenter);
        radial.y = 0;
        if (outward.dot(radial) < 0) outward.negate();

        const projectedHalfExtent =
          Math.abs(outward.x) * entry.extent.x * 0.5 +
          Math.abs(outward.z) * entry.extent.z * 0.5;
        const point = entry.center.clone().addScaledVector(
          outward,
          projectedHalfExtent + entry.size * 0.1,
        );
        const yaw = Math.atan2(outward.x, outward.z);

        return { id: entry.id, point, size: entry.size, yaw };
      });
    };

    return [placeArch(upper), placeArch(lower)];
  }, [model, fit]);
  const curves = useMemo(() => surfaces.flatMap((arch, index) => {
    if (arch.length < 3) return [];
    const curve = new CatmullRomCurve3(arch.map((entry) => entry.point));
    const thickness = Math.max(
      0.002,
      arch.reduce((sum, tooth) => sum + tooth.size, 0) / arch.length * 0.13,
    );
    return [{ id: String(index), curve, thickness }];
  }), [surfaces]);

  return (
    <group>
      {brackets && surfaces.flatMap((arch) => arch.map(({ id, point, size, yaw }) => {
        const toothType = id[1];
        const attachment =
          toothType === "1" || toothType === "2"
            ? <IncisorTwinBracket fdi={id} size={size} />
            : toothType === "3"
              ? <CanineTwinBracket fdi={id} size={size} />
              : toothType === "4" || toothType === "5"
                ? <PremolarTwinBracket fdi={id} size={size} />
                : <MolarBuccalTube fdi={id} size={size} />;

        return (
          <group key={id} position={point} rotation={[0, yaw, 0]}>
            {attachment}
          </group>
        );
      }))}
      {archwire && curves.map(({ id, curve, thickness }) => (
        <mesh key={id} raycast={() => {}}>
          <tubeGeometry args={[curve, 72, thickness, 8, false]} />
          <meshStandardMaterial color="#aab6c2" metalness={0.78} roughness={0.25} />
        </mesh>
      ))}
    </group>
  );
}

function ViewerControls({
  model,
  selected,
  mode,
  view,
  viewNonce,
  onToothEdit,
  readOnly = false,
  researchModel = false,
}: {
  model: Group;
  selected: Object3D | null;
  mode: TransformMode;
  view: ViewName;
  viewNonce: number;
  onToothEdit?: (fdi: string, edit: PhotoToothOffset) => void;
  readOnly?: boolean;
  researchModel?: boolean;
}) {
  const { camera, gl, scene } = useThree();
  const orbitRef = useRef<OrbitControls | null>(null);
  const transformRef = useRef<TransformControls | null>(null);
  const selectedRef = useRef<Object3D | null>(selected);
  const editRef = useRef(onToothEdit);
  useEffect(() => { editRef.current = onToothEdit; }, [onToothEdit]);

  useEffect(() => {
    selectedRef.current = selected;
  }, [selected]);

  const bounds = useMemo(() => {
    const box = new Box3();

    model.traverse((object) => {
      if (object instanceof Mesh && isTooth(object)) {
        box.expandByObject(object);
      }
    });

    if (box.isEmpty()) {
      box.setFromObject(model);
    }

    const center = box.getCenter(new Vector3());
    const radius = Math.max(1, box.getSize(new Vector3()).length() / 2);
    return { center, radius };
  }, [model]);

  useEffect(() => {
    const orbit = new OrbitControls(camera, gl.domElement);
    orbit.enableDamping = true;
    orbit.enablePan = true;
    orbit.rotateSpeed = 0.65;
    orbit.zoomSpeed = 0.8;
    orbit.panSpeed = 0.6;
    orbit.minDistance = bounds.radius * 1.15;
    orbit.maxDistance = bounds.radius * 7;
    orbit.target.copy(bounds.center);
    orbitRef.current = orbit;

    const transform = new TransformControls(camera, gl.domElement);
    transform.setMode(mode);
    transform.setSize(0.72);
    scene.add(transform.getHelper());
    transformRef.current = transform;

    const onMouseDown = () => {
      orbit.enabled = false;
    };
    const onMouseUp = () => {
      orbit.enabled = true;
    };
    const onObjectChange = () => {
      const current = selectedRef.current;
      if (!current || !isTooth(current)) return;
      const fdi = fdiForToothId(String(current.userData.structureId || current.name || ""));
      const base = current.userData.bmBase as StoredTransform | undefined;
      if (fdi && base && editRef.current) {
        const shift = current.position.clone().sub(base.position);
        const localRotation = new Euler().setFromQuaternion(
          base.quaternion.clone().invert().multiply(current.quaternion), "XYZ",
        );
        const clamp = (v: number, limit: number) => Math.max(-limit, Math.min(limit, v));
        const limit = researchModel
          ? Number(current.userData.bmCorrectionLimit) || 0.24 : 0.24;
        const edit: PhotoToothOffset = {
          position: [clamp(shift.x, limit), clamp(shift.y, limit), clamp(shift.z, limit)],
          rotation: [clamp(localRotation.x, researchModel ? 0.55 : 0.32),
            clamp(localRotation.y, researchModel ? 0.55 : 0.32),
            clamp(localRotation.z, researchModel ? 0.55 : 0.32)],
        };
        current.position.copy(base.position).add(new Vector3(...edit.position));
        current.quaternion.copy(base.quaternion).multiply(
          new Quaternion().setFromEuler(new Euler(...edit.rotation)),
        );
        current.userData.bmTarget = {
          position: current.position.clone(),
          quaternion: current.quaternion.clone(),
        } satisfies StoredTransform;
        editRef.current(fdi, edit);
      }
    };

    transform.addEventListener("mouseDown", onMouseDown);
    transform.addEventListener("mouseUp", onMouseUp);
    transform.addEventListener("objectChange", onObjectChange);

    return () => {
      transform.detach();
      transform.removeEventListener("mouseDown", onMouseDown);
      transform.removeEventListener("mouseUp", onMouseUp);
      transform.removeEventListener("objectChange", onObjectChange);
      scene.remove(transform.getHelper());
      transform.dispose();
      orbit.dispose();
      transformRef.current = null;
      orbitRef.current = null;
    };
  }, [bounds.center, bounds.radius, camera, gl.domElement, scene, researchModel]);

  useEffect(() => {
    const orbit = orbitRef.current;
    const transform = transformRef.current;
    if (!orbit || !transform) return;

    transform.setMode(mode);
    if (selected?.visible && !readOnly) transform.attach(selected);
    else transform.detach();
  }, [mode, selected, readOnly]);

  useEffect(() => {
    const orbit = orbitRef.current;
    if (!orbit) return;

    const direction =
      view === "Right"
        ? new Vector3(-1, 0, 0)
        : view === "Left"
          ? new Vector3(1, 0, 0)
          : view === "Upper"
            ? new Vector3(0, 1, 0)
            : view === "Lower"
              ? new Vector3(0, -1, 0)
              : new Vector3(0, 0, 1);

    camera.up.set(
      0,
      view === "Upper" || view === "Lower" ? 0 : 1,
      view === "Upper" ? -1 : view === "Lower" ? 1 : 0,
    );

    orbit.target.copy(bounds.center);
    camera.position
      .copy(bounds.center)
      .add(direction.multiplyScalar(bounds.radius * 2.55));
    camera.lookAt(bounds.center);
    orbit.update();
  }, [bounds.center, bounds.radius, camera, view, viewNonce]);

  useFrame(() => orbitRef.current?.update());

  return null;
}

function MovementAnimator({
  selected,
  animationNonce,
}: {
  selected: Object3D | null;
  animationNonce: number;
}) {
  const animation = useRef<{
    object: Object3D;
    start: StoredTransform;
    target: StoredTransform;
    elapsed: number;
  } | null>(null);

  useEffect(() => {
    if (!selected || !isTooth(selected) || animationNonce === 0) return;

    const base = selected.userData.bmBase as StoredTransform | undefined;
    const storedTarget = selected.userData.bmTarget as StoredTransform | undefined;
    if (!base || !storedTarget) return;

    const target = {
      position: storedTarget.position.clone(),
      quaternion: storedTarget.quaternion.clone(),
    };

    const unchanged =
      target.position.distanceTo(base.position) < 0.001 &&
      1 - Math.abs(target.quaternion.dot(base.quaternion)) < 0.0001;

    if (unchanged) {
      target.position.x += 0.18;
      target.position.y += 0.06;
      target.quaternion.multiply(
        new Quaternion().setFromAxisAngle(new Vector3(0, 0, 1), 0.12),
      );
      selected.userData.bmTarget = {
        position: target.position.clone(),
        quaternion: target.quaternion.clone(),
      } satisfies StoredTransform;
    }

    selected.position.copy(base.position);
    selected.quaternion.copy(base.quaternion);

    animation.current = {
      object: selected,
      start: {
        position: base.position.clone(),
        quaternion: base.quaternion.clone(),
      },
      target,
      elapsed: 0,
    };
  }, [animationNonce, selected]);

  useFrame((_, delta) => {
    const current = animation.current;
    if (!current) return;

    current.elapsed += delta;
    const progress = Math.min(1, current.elapsed / 1.15);
    const eased = 1 - Math.pow(1 - progress, 3);

    current.object.position.lerpVectors(
      current.start.position,
      current.target.position,
      eased,
    );
    current.object.quaternion
      .copy(current.start.quaternion)
      .slerp(current.target.quaternion, eased);

    if (progress >= 1) animation.current = null;
  });

  return null;
}

const ClinicalViewer = forwardRef<ClinicalViewerHandle, Props>(
  function ClinicalViewer({
    onSelectionChange, photoFit, onPhotoToothEdit, selectedFdi, onSelectFdi,
    readOnly = false, showGingiva = true, showBrackets = false, showArchwire = false,
    modelUrl,
  }, ref) {
    const [model, setModel] = useState<Group | null>(null);
    const [selected, setSelected] = useState<Object3D | null>(null);
    const [mode, setMode] = useState<TransformMode>("translate");
    const [view, setView] = useState<ViewName>("Front");
    const [viewNonce, setViewNonce] = useState(0);
    const [animationNonce, setAnimationNonce] = useState(0);
    const [error, setError] = useState<string | null>(null);
    const [loading, setLoading] = useState(true);
    const researchModel = Boolean(modelUrl);

    useEffect(() => {
      let cancelled = false;
      let loaded: Group | null = null;

      async function loadModel() {
        setLoading(true);
        setError(null);
        setSelected(null);

        try {
          const response = await fetch(modelUrl || MODEL_URL);
          if (!response.ok) {
            throw new Error(`Model request failed with HTTP ${response.status}.`);
          }

          const data = await response.arrayBuffer();
          const gltf = await new GLTFLoader().parseAsync(data, "");
          loaded = cloneModel(gltf.scene, researchModel);
          if (researchModel) {
            const fdis = new Set<string>();
            loaded.traverse((item) => {
              if (item instanceof Mesh) {
                const fdi = fdiForToothId(String(item.userData.structureId || item.name || ""));
                if (fdi) fdis.add(fdi);
              }
            });
            if (fdis.size !== 28) throw new Error("Research GLB must contain 28 identifiable FDI teeth");
          }

          if (cancelled) {
            disposeModel(loaded);
            return;
          }

          setModel(loaded);
        } catch (cause) {
          if (!cancelled) {
            setError(
              cause instanceof Error ? cause.message : "The demo model could not load.",
            );
          }
        } finally {
          if (!cancelled) setLoading(false);
        }
      }

      void loadModel();

      return () => {
        cancelled = true;
        if (loaded) disposeModel(loaded);
      };
    }, [modelUrl, researchModel]);

    useEffect(() => {
      if (!model) return;
      model.traverse((object) => {
        if (isReferenceGingiva(object)) object.visible = showGingiva;
      });
    }, [model, showGingiva]);

    // Changes are visual suggestions on a generic source model, not a patient-specific mesh.
    useEffect(() => {
      if (!model || !photoFit) return;
      model.traverse((object) => {
        if (!(object instanceof Mesh) || !isTooth(object)) return;
        const fdi = fdiForToothId(String(object.userData.structureId || object.name || ""));
        const base = object.userData.bmBase as StoredTransform | undefined;
        if (!fdi || !base) return;
        const edit = photoFit.offsets[fdi];
        object.position.copy(base.position);
        object.quaternion.copy(base.quaternion);
        if (edit) {
          object.position.add(new Vector3(...edit.position));
          object.quaternion.multiply(new Quaternion().setFromEuler(new Euler(...edit.rotation)));
        }
        object.visible = !photoFit.absent.includes(fdi);
      });
    }, [model, photoFit]);

    useEffect(() => {
      if (!model || !photoFit || selectedFdi === undefined) return;
      let tooth: Object3D | null = null;
      if (selectedFdi) model.traverse((object) => {
        if (isTooth(object) &&
          fdiForToothId(String(object.userData.structureId || object.name || "")) === selectedFdi) {
          tooth = object;
        }
      });
      setSelected(tooth);
    }, [model, Boolean(photoFit), selectedFdi]);

    const selectedLabel = labelFor(selected);
    const selectedToothFdi = selected
      ? fdiForToothId(String(selected.userData.structureId || selected.name || "")) : null;

    useEffect(() => {
      onSelectionChange?.(selectedLabel);
    }, [onSelectionChange, selectedLabel]);

    const showInitial = () => {
      if (!selected) return;
      const base = selected.userData.bmBase as StoredTransform | undefined;
      if (!base) return;
      selected.position.copy(base.position);
      selected.quaternion.copy(base.quaternion);
    };

    const showTarget = () => {
      if (!selected) return;
      const target = selected.userData.bmTarget as StoredTransform | undefined;
      if (!target) return;
      selected.position.copy(target.position);
      selected.quaternion.copy(target.quaternion);
    };

    const previewMovement = useCallback(() => {
      if (!selected) return;
      setAnimationNonce((value) => value + 1);
    }, [selected]);

    useImperativeHandle(
      ref,
      () => ({
        setView(nextView) {
          setView(nextView);
          setViewNonce((value) => value + 1);
        },
        showInitial,
        showTarget,
        previewMovement,
      }),
      [selected],
    );

    return (
      <div className="clinical-viewer">
        {loading && (
          <div className="clinical-viewer__message" role="status">
            <span className="clinical-loader" aria-hidden="true" />
            <strong>Loading dental reference</strong>
          </div>
        )}

        {error && (
          <div className="clinical-viewer__message is-error" role="alert">
            <strong>3D reference unavailable</strong>
            <span>{error}</span>
          </div>
        )}

        {model && !error && (
          <>
            <Canvas
              camera={{ fov: 35, near: 0.01, far: 1000 }}
              dpr={[1, 1.5]}
              onPointerMissed={() => { setSelected(null); onSelectFdi?.(null); }}
            >
              <color attach="background" args={["#edf1f7"]} />
              <ambientLight intensity={1.1} />
              <hemisphereLight args={["#fffdf8", "#8b91a0", 1.6]} />
              <directionalLight position={[-4, 6, 7]} intensity={2.4} />
              <directionalLight position={[5, 1, -5]} intensity={1.4} />
              <SceneModel
                model={model}
                selected={selected}
                onSelect={(object) => {
                  setSelected(object);
                  onSelectFdi?.(fdiForToothId(String(object.userData.structureId || object.name || "")));
                }}
              />
              <ApplianceIllustration
                model={model} fit={photoFit ?? null}
                brackets={showBrackets} archwire={showArchwire}
              />
              <ViewerControls
                model={model}
                selected={selected}
                mode={mode}
                view={view}
                viewNonce={viewNonce}
                onToothEdit={photoFit && !readOnly ? onPhotoToothEdit : undefined}
                readOnly={readOnly}
                researchModel={researchModel}
              />
              {!photoFit && <MovementAnimator selected={selected} animationNonce={animationNonce} />}
            </Canvas>

            <div className="clinical-viewer__views" role="group" aria-label="3D camera view">
              {(["Front", "Right", "Left", "Upper", "Lower"] as const).map((cameraView) => (
                <button type="button" key={cameraView}
                  className={cameraView === view ? "is-active" : ""}
                  aria-pressed={cameraView === view}
                  onClick={() => {
                    setView(cameraView);
                    setViewNonce((value) => value + 1);
                  }}>
                  {cameraView}
                </button>
              ))}
            </div>
            {!readOnly && selected && (
            <div className="clinical-viewer__controls">
              <div className="clinical-viewer__control-group">
                <button
                  className={`viewer-mode-button${mode === "translate" ? " is-active" : ""}`}
                  type="button"
                  disabled={!selected}
                  onClick={() => setMode("translate")}
                >
                  Move
                </button>
                <button
                  className={`viewer-mode-button${mode === "rotate" ? " is-active" : ""}`}
                  type="button"
                  disabled={!selected}
                  onClick={() => setMode("rotate")}
                >
                  Rotate
                </button>
                <button
                  className="viewer-mode-button"
                  type="button"
                  disabled={!selected}
                  onClick={photoFit && selectedToothFdi
                    ? () => onPhotoToothEdit?.(selectedToothFdi, { position: [0, 0, 0], rotation: [0, 0, 0] })
                    : showInitial}
                >
                  {photoFit ? "Reset tooth" : "Initial"}
                </button>
                {!photoFit && (
                  <>
                    <button className="viewer-mode-button" type="button" disabled={!selected}
                      onClick={showTarget}>Target</button>
                    <button className="viewer-preview-button" type="button" disabled={!selected}
                      onClick={previewMovement}>Preview movement</button>
                  </>
                )}
              </div>
            </div>
            )}

            {researchModel ? (
              <a className="clinical-viewer__credit"
                href="https://github.com/SJTUzhou/3D-Teeth-Reconstruction-from-Five-Intra-oral-Images"
                target="_blank" rel="noreferrer">
                Public research approximation · SJTU five-photo model · clinician correction required
              </a>
            ) : (
              <a className="clinical-viewer__credit"
                href="https://github.com/organui/teeth-3d" target="_blank" rel="noreferrer">
                Generic dental reference: BodyParts3D / DBCLS · CC BY-SA 2.1 JP · adapted by OrganUI
              </a>
            )}

          </>
        )}
      </div>
    );
  },
);

export default ClinicalViewer;
