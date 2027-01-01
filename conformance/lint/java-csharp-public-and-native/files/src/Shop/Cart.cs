namespace Shop
{
    /// <hih key="intent">Shopping cart.</hih>
    public class Cart
    {
        /// @hih intent: Adds an item.
        [Hih(Intent = "Adds an item.")]
        public void Add() { }

        public void Clear() { }

        void Recalc() { }

        internal void Sync() { }
    }

    interface IStore
    {
        void Save();
    }
}
