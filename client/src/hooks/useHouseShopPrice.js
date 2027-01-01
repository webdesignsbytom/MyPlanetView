// Auth
import { useAuth } from '@/auth/AuthContext';
// Hooks
import useShopCatalogue, { catalogueProduct } from '@/hooks/useShopCatalogue';
// Utils
import { formatPence, fromPrice } from '@/utils/shop/shopRules';

/**
 * A shop product's (`productKey`) lowest price in the catalogue, written in its currency ("£7.50"),
 * as the shop page's cards give it: null until the catalogue's in. Our own shop adverts' price
 * (HouseCardTile's filled tickets, HouseShopArt's HouseShopPrice).
 */
export default function useHouseShopPrice(productKey) {
  const { user } = useAuth();
  const { catalogue } = useShopCatalogue(user?.id);
  const price = fromPrice(catalogueProduct(catalogue, productKey));
  return price === null ? null : formatPence(price, catalogue?.currency);
}
