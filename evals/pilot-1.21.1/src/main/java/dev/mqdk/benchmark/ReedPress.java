package dev.mqdk.benchmark;

import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.Containers;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.MenuProvider;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BaseEntityBlock;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.BlockHitResult;
import net.neoforged.neoforge.items.ItemStackHandler;

public final class ReedPress extends BaseEntityBlock {
    public static final BooleanProperty ACTIVE = BlockStateProperties.LIT;
    public static final int CYCLE = 80;
    public static final MapCodec<ReedPress> CODEC = simpleCodec(ReedPress::new);

    ReedPress(Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(ACTIVE, false));
    }

    @Override protected MapCodec<? extends BaseEntityBlock> codec() { return CODEC; }
    @Override protected RenderShape getRenderShape(BlockState state) { return RenderShape.MODEL; }
    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> states) {
        states.add(ACTIVE);
    }

    @Override public State newBlockEntity(BlockPos position, BlockState state) {
        return new State(position, state);
    }

    @Override public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
        return level.isClientSide ? null : createTickerHelper(type, BenchmarkMod.PRESS_STATE.get(), State::tick);
    }

    @Override protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos,
                                                         Player player, BlockHitResult hit) {
        if (!level.isClientSide && level.getBlockEntity(pos) instanceof State press) {
            player.openMenu(press);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    @Override protected void onRemove(BlockState state, Level level, BlockPos pos, BlockState next, boolean moving) {
        if (!level.isClientSide && !state.is(next.getBlock()) && level.getBlockEntity(pos) instanceof State press) {
            for (int i = 0; i < press.slots.getSlots(); i++) {
                ItemStack stack = press.slots.getStackInSlot(i);
                Containers.dropItemStack(level, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, stack);
            }
        }
        super.onRemove(state, level, pos, next, moving);
    }

    public static final class State extends BlockEntity implements MenuProvider {
        final ItemStackHandler slots = new ItemStackHandler(2) {
            @Override protected void onContentsChanged(int slot) { setChanged(); }
            @Override public boolean isItemValid(int slot, ItemStack stack) {
                return slot == 0 && stack.is(BenchmarkMod.REED_HEAD.get());
            }
        };
        private int remaining;
        private final ContainerData data = new ContainerData() {
            @Override public int get(int index) { return remaining; }
            @Override public void set(int index, int value) { remaining = value; }
            @Override public int getCount() { return 1; }
        };

        State(BlockPos pos, BlockState state) { super(BenchmarkMod.PRESS_STATE.get(), pos, state); }

        @Override public Component getDisplayName() { return Component.translatable("block.mqdkbench.reed_press"); }
        @Override public ReedMenu createMenu(int id, Inventory inventory, Player player) {
            return new ReedMenu(id, inventory, this, slots, data);
        }

        // Cosmetic only. Alternate the latch without changing the cycle or world RNG.
        private boolean lowLatch;

        public boolean start() {
            if (!(level instanceof ServerLevel server) || remaining != 0 || !canProcess()) return false;
            remaining = CYCLE;
            level.setBlock(worldPosition, getBlockState().setValue(ACTIVE, true), UPDATE_ALL);
            lowLatch = !lowLatch;
            server.playSound(null, worldPosition, BenchmarkMod.PRESS_CLACK.get(), SoundSource.BLOCKS,
                0.8F, lowLatch ? 0.97F : 1.03F);
            setChanged();
            return true;
        }

        private boolean canProcess() {
            return slots.getStackInSlot(0).is(BenchmarkMod.REED_HEAD.get()) && hasOutputRoom(slots.getStackInSlot(1));
        }

        private static void tick(Level level, BlockPos pos, BlockState state, State press) {
            if (press.remaining <= 0) return;
            press.remaining--;
            if (press.remaining == 0) {
                if (press.canProcess()) {
                    press.slots.extractItem(0, 1, false);
                    var output = press.slots.getStackInSlot(1);
                    press.slots.setStackInSlot(1, new ItemStack(BenchmarkMod.PULP.get(), output.getCount() + 1));
                    if (level instanceof ServerLevel server) {
                        server.sendParticles(BenchmarkMod.CHAFF.get(), pos.getX() + 0.5, pos.getY() + 1.05,
                            pos.getZ() + 0.5, 10, 0.18, 0.02, 0.18, 0.045);
                        server.sendParticles(ParticleTypes.POOF, pos.getX() + 0.5, pos.getY() + 1.05,
                            pos.getZ() + 0.5, 3, 0.06, 0.01, 0.06, 0.025);
                        server.playSound(null, pos, BenchmarkMod.PRESS_SETTLE.get(), SoundSource.BLOCKS, 0.68F, 1);
                    }
                }
                level.setBlock(pos, state.setValue(ACTIVE, false), UPDATE_ALL);
            }
            press.setChanged();
        }

        @Override protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
            super.loadAdditional(tag, registries);
            slots.deserializeNBT(registries, tag.getCompound("Slots"));
            remaining = Math.clamp(tag.getInt("Remaining"), 0, CYCLE);
        }

        @Override protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
            super.saveAdditional(tag, registries);
            tag.put("Slots", slots.serializeNBT(registries));
            tag.putInt("Remaining", remaining);
        }
    }

    static boolean hasOutputRoom(ItemStack output) {
        return output.isEmpty() || output.is(BenchmarkMod.PULP.get()) && output.getCount() < output.getMaxStackSize();
    }
}
