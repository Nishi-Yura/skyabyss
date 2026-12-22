package jp.revati.skyabyss.world.continent;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;

// 船着き場の桟橋を水の上まで延ばす (はじまりの島と内海の渡し船。部品の桟橋は短く、置き場が岸から離れると陸の上で終わっていた)。
// 部品の印 stand から ferry への向きに、板の道 (幅 3) を水の上へ 5 ブロック出るまで (最長 MAX) 延ばし、水の上は杭を海の底まで打つ。
// 陸の上が高ければ削る。延ばした先の点を新しい ferry の印にする (水が見つからなければ元のまま)。
// 崖の上の船着き場 (海面より CLIFF 以上高い) は、桟橋の先に海面まで下りる木組みの階段塔と、舟のつながった低い船着き場を足す
// (12/22。平らな桟橋だけが崖から突き出ていた)。渡し守と乗り降りは上のまま
final class ContinentPiers {
    static final int MAX = 48;
    static final int OVER_WATER = 5;
    static final int CLIFF = 4;

    private ContinentPiers() {
    }

    static BlockPos extend(ServerLevel level, BlockPos ferry, BlockPos stand) {
        int dx = ferry.getX() - stand.getX();
        int dz = ferry.getZ() - stand.getZ();
        Direction dir = Math.abs(dx) >= Math.abs(dz) ? (dx >= 0 ? Direction.EAST : Direction.WEST) : (dz >= 0 ? Direction.SOUTH : Direction.NORTH);
        Direction side = dir.getClockWise();
        int deck = ferry.getY() - 1;
        // 先に水があるかを見る
        int reach = -1;
        int wet = 0;
        for (int k = 1; k <= MAX; k++) {
            BlockPos c = ferry.relative(dir, k);
            if (water(level, c.getX(), c.getZ())) {
                if (++wet >= OVER_WATER) {
                    reach = k;
                    break;
                }
            }
        }
        if (reach < 0) {
            return ferry;
        }
        BlockState plank = Blocks.SPRUCE_PLANKS.defaultBlockState();
        BlockState post = Blocks.SPRUCE_LOG.defaultBlockState().setValue(RotatedPillarBlock.AXIS, Direction.Axis.Y);
        BlockState fence = Blocks.SPRUCE_FENCE.defaultBlockState();
        for (int k = 1; k <= reach; k++) {
            BlockPos c = ferry.relative(dir, k).atY(deck);
            for (int s = -1; s <= 1; s++) {
                BlockPos p = c.relative(side, s);
                level.setBlock(p, plank, 2);
                for (int y = 1; y <= 3; y++) {
                    BlockPos a = p.above(y);
                    if (!level.getBlockState(a).isAir() && level.getFluidState(a).isEmpty()) {
                        level.setBlock(a, Blocks.AIR.defaultBlockState(), 2);
                    }
                }
                // 下が水か空なら、杭 (三つおきの両端) か何もしない
                if (Math.abs(s) == 1 && k % 3 == 0) {
                    for (int y = deck - 1; y > level.getMinBuildHeight() + 1; y--) {
                        BlockPos q = new BlockPos(p.getX(), y, p.getZ());
                        BlockState b = level.getBlockState(q);
                        if (!b.isAir() && b.getFluidState().isEmpty()) {
                            break;
                        }
                        level.setBlock(q, post, 2);
                    }
                    level.setBlock(p.above(), fence, 2);
                }
            }
        }
        // 先の灯り (両端の柵の上)
        BlockPos end = ferry.relative(dir, reach).atY(deck);
        for (int s : new int[] {-1, 1}) {
            BlockPos p = end.relative(side, s).above();
            level.setBlock(p, fence, 2);
            level.setBlock(p.above(), Blocks.LANTERN.defaultBlockState(), 2);
        }
        if (deck - level.getSeaLevel() >= CLIFF) {
            tower(level, ferry.relative(dir, reach).atY(deck), dir, side);
        }
        return ferry.relative(dir, reach - 1);
    }

    // 階段塔: 桟橋の先 end の外側 7x7 の輪 (幅 2) を、一辺 3 段ずつ下りながら回る。外と内に手すり、四隅に柱、踊り場ごとに灯り。
    // 桟橋の先からの座標は a (沖へ 0〜) と s (横)。海面のすぐ上 (y = 海面の高さ) に床と、沖へ延びる低い桟橋
    private static void tower(ServerLevel level, BlockPos end, Direction dir, Direction side) {
        BlockState plank = Blocks.SPRUCE_PLANKS.defaultBlockState();
        BlockState beam = Blocks.STRIPPED_SPRUCE_LOG.defaultBlockState();
        BlockState fence = Blocks.SPRUCE_FENCE.defaultBlockState();
        BlockState lantern = Blocks.LANTERN.defaultBlockState();
        int deck = end.getY();
        int low = level.getSeaLevel();
        // 塔の通る所を空ける (崖の張り出し)。海の中は触らない
        for (int a = 1; a <= 9; a++) {
            for (int s = -4; s <= 4; s++) {
                for (int y = low; y <= deck + 3; y++) {
                    set(level, end, dir, side, a, s, y, Blocks.AIR.defaultBlockState());
                }
            }
        }
        for (int[] c : new int[][] {{1, -4}, {1, 4}, {9, -4}, {9, 4}, {5, 0}}) {
            pile(level, end, dir, side, c[0], c[1], deck + (c[1] == 0 ? 1 : 2));
        }
        // 上の踊り場 (桟橋の先から続く床)
        for (int s = -3; s <= 3; s++) {
            for (int a = 2; a <= 3; a++) {
                set(level, end, dir, side, a, s, deck, plank);
            }
            set(level, end, dir, side, 1, s, deck, plank);
            if (Math.abs(s) > 1) {
                set(level, end, dir, side, 1, s, deck + 1, fence);
            }
            if (Math.abs(s) <= 1) {
                rail(level, end, dir, side, 4, s, deck, plank, fence);
            }
        }
        for (int a = 2; a <= 3; a++) {
            rail(level, end, dir, side, a, 4, deck, plank, fence);
            rail(level, end, dir, side, a, -4, deck, plank, fence);
        }
        // 四辺を回って下りる。辺 0 = 右 (沖へ)、1 = 沖 (左へ)、2 = 左 (岸へ)、3 = 岸 (右へ)
        int y = deck;
        for (int leg = 0; y > low; leg = (leg + 1) & 3) {
            Direction go = switch (leg) {
                case 0 -> dir;
                case 1 -> side.getOpposite();
                case 2 -> dir.getOpposite();
                default -> side;
            };
            BlockState step = Blocks.SPRUCE_STAIRS.defaultBlockState().setValue(StairBlock.FACING, go.getOpposite());
            for (int k = 0; k < 3; k++) {
                boolean down = y > low;
                for (int w = -1; w <= 2; w++) {
                    // w = 0・1 は通り道、-1 は内の手すり、2 は外の手すり
                    int[] q = switch (leg) {
                        case 0 -> new int[] {4 + k, 2 + w};
                        case 1 -> new int[] {7 + w, 1 - k};
                        case 2 -> new int[] {6 - k, -2 - w};
                        default -> new int[] {3 - w, -1 + k};
                    };
                    if (w == 0 || w == 1) {
                        set(level, end, dir, side, q[0], q[1], y, down ? step : plank);
                    } else {
                        rail(level, end, dir, side, q[0], q[1], y, plank, fence);
                    }
                }
                if (down) {
                    y--;
                }
            }
            // 角の踊り場 (2x2) と外の手すり、灯り
            int ca = leg == 0 || leg == 1 ? 7 : 2;
            int cs = leg == 1 || leg == 2 ? -3 : 2;
            for (int i = 0; i < 2; i++) {
                for (int j = 0; j < 2; j++) {
                    set(level, end, dir, side, ca + i, cs + j, y, plank);
                }
                rail(level, end, dir, side, ca == 7 ? 9 : 1, cs + i, y, plank, fence);
                rail(level, end, dir, side, ca + i, cs == 2 ? 4 : -4, y, plank, fence);
            }
            set(level, end, dir, side, ca == 7 ? 9 : 1, cs == 2 ? 3 : -3, y + 2, lantern);
            if (y > low) {
                // 角の下の梁 (下の段の頭まで 12 空くので当たらない)
                set(level, end, dir, side, ca == 7 ? 8 : 2, cs == 2 ? 3 : -3, y - 1, beam);
            }
        }
        // 海面の床と低い桟橋。端ごとに杭
        for (int a = 1; a <= 17; a++) {
            int half = a <= 9 ? 4 : 1;
            for (int s = -half; s <= half; s++) {
                BlockPos at = at(end, dir, side, a, s, low);
                if (level.getBlockState(at).isAir()) {
                    level.setBlock(at, plank, 2);
                }
            }
            if (a > 9 && a % 3 == 2) {
                pile(level, end, dir, side, a, -1, low);
                pile(level, end, dir, side, a, 1, low);
                set(level, end, dir, side, a, -1, low + 1, fence);
                set(level, end, dir, side, a, 1, low + 1, fence);
                set(level, end, dir, side, a, a % 2 == 0 ? -1 : 1, low + 2, lantern);
            }
        }
        // 沖へ出る口 (床の高さの手すりを切る)
        for (int s = -1; s <= 1; s++) {
            for (int h = 1; h <= 2; h++) {
                set(level, end, dir, side, 9, s, low + h, Blocks.AIR.defaultBlockState());
            }
        }
        boat(level, end, dir, side, low);
    }

    // つないだ小舟 (長さ 6・幅 3、帆柱と帆)。まわりがぜんぶ水のときだけ
    private static void boat(ServerLevel level, BlockPos end, Direction dir, Direction side, int low) {
        for (int a = 10; a <= 17; a++) {
            for (int s = 3; s <= 7; s++) {
                if (level.getFluidState(at(end, dir, side, a, s, low - 1)).isEmpty() || !level.getBlockState(at(end, dir, side, a, s, low)).isAir()) {
                    return;
                }
            }
        }
        BlockState hull = Blocks.DARK_OAK_PLANKS.defaultBlockState();
        BlockState edge = Blocks.DARK_OAK_SLAB.defaultBlockState();
        for (int a = 11; a <= 16; a++) {
            boolean tip = a == 11 || a == 16;
            for (int s = 4; s <= 6; s++) {
                if (tip && s != 5) {
                    continue;
                }
                set(level, end, dir, side, a, s, low - 1, hull);
                if (tip) {
                    set(level, end, dir, side, a, s, low, Blocks.DARK_OAK_STAIRS.defaultBlockState().setValue(StairBlock.FACING, a == 11 ? dir.getOpposite() : dir));
                } else if (s != 5) {
                    set(level, end, dir, side, a, s, low, edge);
                }
            }
        }
        for (int h = 0; h <= 4; h++) {
            set(level, end, dir, side, 14, 5, low + h, Blocks.DARK_OAK_FENCE.defaultBlockState());
            if (h >= 2) {
                set(level, end, dir, side, 14, 4, low + h, Blocks.WHITE_WOOL.defaultBlockState());
                set(level, end, dir, side, 14, 6, low + h, Blocks.WHITE_WOOL.defaultBlockState());
            }
        }
        set(level, end, dir, side, 12, 5, low, Blocks.BARREL.defaultBlockState());
    }

    private static BlockPos at(BlockPos end, Direction dir, Direction side, int a, int s, int y) {
        return end.relative(dir, a).relative(side, s).atY(y);
    }

    private static void set(ServerLevel level, BlockPos end, Direction dir, Direction side, int a, int s, int y, BlockState state) {
        level.setBlock(at(end, dir, side, a, s, y), state, state.isAir() ? 2 : 3);
    }

    private static void rail(ServerLevel level, BlockPos end, Direction dir, Direction side, int a, int s, int y, BlockState plank, BlockState fence) {
        set(level, end, dir, side, a, s, y, plank);
        set(level, end, dir, side, a, s, y + 1, fence);
    }

    // top から海の底まで打つ柱
    private static void pile(ServerLevel level, BlockPos end, Direction dir, Direction side, int a, int s, int top) {
        BlockState post = Blocks.SPRUCE_LOG.defaultBlockState();
        for (int y = top; y > level.getMinBuildHeight() + 1; y--) {
            BlockPos q = at(end, dir, side, a, s, y);
            BlockState b = level.getBlockState(q);
            if (y < level.getSeaLevel() - 1 && !b.isAir() && b.getFluidState().isEmpty()) {
                break;
            }
            level.setBlock(q, post, 2);
        }
    }

    static boolean water(ServerLevel level, int x, int z) {
        int top = level.getHeight(Heightmap.Types.WORLD_SURFACE, x, z) - 1;
        return !level.getFluidState(new BlockPos(x, top, z)).isEmpty();
    }
}
