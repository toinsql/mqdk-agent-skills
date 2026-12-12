package dev.mqdk.benchmark;

import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.inventory.ContainerLevelAccess;
import net.minecraft.world.inventory.SimpleContainerData;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.items.IItemHandler;
import net.neoforged.neoforge.items.ItemStackHandler;
import net.neoforged.neoforge.items.SlotItemHandler;

final class ReedMenu extends AbstractContainerMenu {
    private final ReedPress.State press;
    private final ContainerData data;

    ReedMenu(int id, Inventory inventory) {
        this(id, inventory, null, new ItemStackHandler(2), new SimpleContainerData(1));
    }

    ReedMenu(int id, Inventory inventory, ReedPress.State press, IItemHandler items, ContainerData data) {
        super(BenchmarkMod.PRESS_MENU.get(), id);
        this.press = press;
        this.data = data;
        addSlot(new SlotItemHandler(items, 0, 44, 35));
        addSlot(new SlotItemHandler(items, 1, 115, 35) {
            @Override public boolean mayPlace(ItemStack stack) { return false; }
        });
        for (int row = 0; row < 3; row++) {
            for (int col = 0; col < 9; col++) addSlot(new Slot(inventory, col + row * 9 + 9, 8 + col * 18, 84 + row * 18));
        }
        for (int col = 0; col < 9; col++) addSlot(new Slot(inventory, col, 8 + col * 18, 142));
        addDataSlots(data);
    }

    int remaining() { return data.get(0); }

    boolean start(Player player) { return press != null && stillValid(player) && press.start(); }

    @Override public boolean stillValid(Player player) {
        return press == null || !press.isRemoved() && stillValid(
            ContainerLevelAccess.create(player.level(), press.getBlockPos()), player, BenchmarkMod.PRESS.get()
        );
    }

    @Override public ItemStack quickMoveStack(Player player, int index) {
        Slot source = slots.get(index);
        if (!source.hasItem()) return ItemStack.EMPTY;
        ItemStack sourceStack = source.getItem();
        ItemStack result = sourceStack.copy();
        if (index < 2 ? !moveItemStackTo(sourceStack, 2, slots.size(), true)
                      : !moveItemStackTo(sourceStack, 0, 1, false)) return ItemStack.EMPTY;
        if (sourceStack.isEmpty()) source.set(ItemStack.EMPTY);
        else source.setChanged();
        return result;
    }
}
