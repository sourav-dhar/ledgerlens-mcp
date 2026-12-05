"""Synthetic watchlists.

Every name here is invented: none belongs to a real person or organisation, and any
resemblance is coincidence. The list sources are real programmes the screening vendor
would cover; the entries are not.
"""

from typing import Final, Literal

ListSource = Literal["UN_SC", "OFAC_SDN", "MHA_UAPA", "INTERNAL_PEP"]

WATCHLISTS: Final[dict[ListSource, tuple[str, ...]]] = {
    "UN_SC": (
        "Borislav Grundmann",
        "Tahir Al Mansoori",
        "Ostrava Trading Syndicate",
        "Kasimir Vondrak",
        "Yusuf Haddad Rahimi",
        "Lazar Pelikanov",
        "Mirela Dostanic",
        "Anselm Kortrijk",
        "Dmitri Vasilkov Okafor",
        "Nuraini Sebastiao",
        "Halvard Kesselring",
        "Zorica Bandalovic",
    ),
    "OFAC_SDN": (
        "Rafael Montoya Quintero",
        "Cartel del Sol Holdings",
        "Emeka Ndulue Bassey",
        "Tomas Vrbicky",
        "Sergei Kovalenko Marsh",
        "Lian Wei Zhong Shipping",
        "Idris Abubakar Danjuma",
        "Carmelo Estrada Villanueva",
        "Oksana Prylutska Ferreira",
        "Baraka Mwangulu Holdings",
        "Henrik Soderlund Aziz",
        "Valentina Crespo Almada",
    ),
    "MHA_UAPA": (
        "Harbans Lal Dhaliwal",
        "Mukund Rao Pendyala",
        "Jagdev Karamchand Sutariya",
        "Nilkanth Raghunandan Bhosale",
        "Tejpal Singh Brar Kalsi",
        "Surendra Vishwakarma Pillai",
        "Gulzar Ahmed Peerzade",
        "Bhaskar Mohanty Dhal",
        "Amarjit Kaur Sidhwani",
        "Rangarajan Seshadri Iyengar",
        "Sakharam Waghmare Tupe",
        "Parvez Alam Qureshi Khot",
    ),
    "INTERNAL_PEP": (
        "Vikrant Shekhawat Rathod",
        "Madhavi Lakshmanan Nair",
        "Ranjit Dev Chaturvedi",
        "Sunanda Prabhakar Joglekar",
        "Girish Chandrasekhar Hegde",
        "Anuradha Venkataraghavan",
        "Devendra Pratap Solanki",
        "Kalpana Muthuswamy Rengan",
        "Yashwant Bhalchandra Gadre",
        "Ishwari Narasimhan Tandon",
        "Prakash Vithoba Kamble Deshmukh",
        "Leela Subramaniam Pisharody",
        # A family of near-identical entries, as vendors list relatives and aliases together.
        "Ramesh Gaikwad Patel",
        "Ramesh Gaykwad Patil",
        "Rameshwar Gaikwad Patil",
        "Ramesh Gaikwad Pathil",
        "Ramesh Gaikwad Patil Jr",
        "Ramesh Gaikwad Patil",
    ),
}
