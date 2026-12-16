// SPDX-License-Identifier: MIT
pragma solidity >=0.8.27 <0.10.0;

interface IRegistar {
    function registriraj(bytes32 sazetak, string calldata naziv)
        external returns (uint256 id);
    function prenesi(uint256 id, address noviVlasnik) external;
    function vlasnikRada(uint256 id) external view returns (address);
}

// Registar iz predavanja 07 s ispravcima iz predavanja 08:
// provjera adrese 0 pri prijenosu i uloga administratora za oznaku spora.
// Predavanje 10: vlasnik povezuje rad s metapodacima na IPFS-u (CID).
contract Registar is IRegistar {
    struct Rad {
        address vlasnik;
        bytes32 sazetak;
        string naziv;
        uint256 vrijeme;
        bool sporan;
    }

    address public immutable administrator;
    mapping(uint256 => Rad) public radovi;
    mapping(bytes32 => uint256) public idPoSazetku;
    uint256 public brojRadova;
    // CID metapodataka (JSON na IPFS-u); izvan strukture Rad,
    // pa funkcija radovi(id) i ABI iz predavanja 09 ostaju isti
    mapping(uint256 => string) public metapodaci;

    event Registriran(uint256 indexed id, address indexed vlasnik, bytes32 sazetak);
    event Prenesen(uint256 indexed id, address indexed od, address indexed na);
    event OznakaSpora(uint256 indexed id, bool sporan);
    event MetapodaciPostavljeni(uint256 indexed id, string cid);

    error VecRegistriran(bytes32 sazetak, uint256 id);
    error NisiVlasnik(uint256 id, address pozivatelj);
    error NepostojeciRad(uint256 id);
    error NevaljanaAdresa();
    error SamoAdministrator(address pozivatelj);

    constructor() {
        administrator = msg.sender;
    }

    modifier samoVlasnik(uint256 id) {
        require(
            radovi[id].vlasnik == msg.sender,
            NisiVlasnik(id, msg.sender)
        );
        _;
    }

    modifier samoAdministrator() {
        require(msg.sender == administrator, SamoAdministrator(msg.sender));
        _;
    }

    function registriraj(bytes32 sazetak, string calldata naziv)
        external returns (uint256 id)
    {
        require(
            idPoSazetku[sazetak] == 0,
            VecRegistriran(sazetak, idPoSazetku[sazetak])
        );
        id = ++brojRadova;
        radovi[id] = Rad(msg.sender, sazetak, naziv, block.timestamp, false);
        idPoSazetku[sazetak] = id;
        emit Registriran(id, msg.sender, sazetak);
    }

    function prenesi(uint256 id, address noviVlasnik)
        external samoVlasnik(id)
    {
        require(noviVlasnik != address(0), NevaljanaAdresa());
        radovi[id].vlasnik = noviVlasnik;
        emit Prenesen(id, msg.sender, noviVlasnik);
    }

    function postaviMetapodatke(uint256 id, string calldata cid)
        external samoVlasnik(id)
    {
        metapodaci[id] = cid;
        emit MetapodaciPostavljeni(id, cid);
    }

    function oznaciSporan(uint256 id, bool sporan) external samoAdministrator {
        require(id != 0 && id <= brojRadova, NepostojeciRad(id));
        radovi[id].sporan = sporan;
        emit OznakaSpora(id, sporan);
    }

    function vlasnikRada(uint256 id) external view returns (address) {
        require(id != 0 && id <= brojRadova, NepostojeciRad(id));
        return radovi[id].vlasnik;
    }
}
